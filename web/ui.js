"use strict";
const $ = id => document.getElementById(id);
const form = $("config");
const steps = [];
const screenPanel = document.querySelector(".screen");
let sites;
const rejecting = () => form.elements.expected.value === "Rejected";
const normalMark = $("mark").getAttribute("d");
let busy = false;
$("guide").onclick = () => document.querySelector("dialog").showModal();
$("close").onclick = () => document.querySelector("dialog").close();
function reveal(show) {
  $("password").type = show ? "text" : "password";
  $("show").classList.toggle("active", show);
  $("show").setAttribute("aria-label", show ? "Hide password" : "Show password");
}
$("show").onclick = () => reveal($("password").type === "password");
function configure(changedSite) {
  const key = $("profile").value;
  const local = key === "practice";
  const item = sites[key];
  reveal(false);
  $("site").href = item.url;
  $("site").textContent = $("site").href;
  $("username").readOnly = $("password").readOnly = !local;
  $("scenario").hidden = $("scenario").disabled = local;
  if (changedSite) {
    form.elements.expected.value = "Accepted";
    $("username").value = item.username;
  }
  $("password").value = !local && rejecting() ? item.rejected : item.password;
  $("hint").textContent = local ? "Use test data only. LoginCheck predicts the outcome from both fields." :
    "Uses the site's public practice account. One submission per browser.";
}
function checkBrowsers() {
  const first = $("browsers").querySelector("input");
  first.setCustomValidity($("browsers").querySelector(":checked") ? "" : "Select at least one browser.");
}
form.onchange = event => {
  if (event.target.name === "profile") configure(true);
  if (event.target.name === "expected") configure(false);
  if (event.target.name === "browsers") checkBrowsers();
};
function display(status, message, step) {
  screenPanel.dataset.state = status;
  $("state").textContent = status;
  $("message").textContent = message;
  const symbols = {Failed:"M155 74l14 14m0-14-14 14",Inconclusive:"M162 72v10m0 6v.1",Running:"M162 70v11l7 5"};
  $("mark").setAttribute("d",symbols[status] || normalMark);
  steps.forEach((item,i) => {
    item.className = i < step || status === "Passed" ? "done" :
      i > step ? "" : status === "Running" ? "active" : "stop";
  });
}
function record(result) {
  $("empty").hidden = true;
  $("count").textContent = Number($("count").textContent) + 1;
  const row = document.createElement("div");
  row.className = "row";
  function add(tag, text) {
    const child = document.createElement(tag);
    child.textContent = text;
    row.append(child);
    return child;
  }
  add("b", result.status).className = result.status;
  add("strong", result.browser + " " + result.version + " · " + result.site);
  add("small", "Expected " + result.expected + " · Observed " + result.observed + " · " + result.seconds + " s · " + result.when);
  add("small",result.message);
  if (result.screenshot) row.append(linkTo(result.screenshot,"Screenshot"));
  $("rows").prepend(row);
}
function linkTo(url, text) {
  const link = document.createElement("a");
  link.href = url;
  link.textContent = text;
  link.target = "_blank";
  link.rel = "noopener";
  return link;
}
form.onsubmit = async event => {
  event.preventDefault();
  if (busy) return;
  const fields = new FormData(form);
  const req = {profile: fields.get("profile"),
               browsers: fields.getAll("browsers")};
  if (req.profile === "practice") {
    req.username = fields.get("username");
    req.password = fields.get("password");
  } else {
    req.expected = fields.get("expected");
  }
  $("summary").hidden = true;
  const results = [];
  reveal(false);
  busy = true;
  form.inert = true;
  $("run").disabled = true;
  $("run").querySelector("span").textContent = "Running test…";
  const start = performance.now();
  const timer = setInterval(() => $("timer").textContent = ((performance.now()-start)/1000).toFixed(2)+" s", 100);
  let step = 0;
  if (screenPanel.getBoundingClientRect().top < 0 || window.innerWidth <= 900) {
    screenPanel.scrollIntoView({block:"start", behavior:"smooth"});
  }
  display("Running","Starting a fresh browser session…",0);
  try {
    const response = await fetch("run", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(req)
    });
    if (!response.ok) {
      display("Inconclusive",response.status === 409 ? "A test is already running." : "Check the form or restart the local app.",0);
      return;
    }
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    while (true) {
      const {value,done} = await reader.read();
      if (done) throw new Error();
      buffer += value;
      const lines = buffer.split("\n");
      buffer = lines.pop();
      for (const line of lines) {
        const data = JSON.parse(line);
        if (data.result) {
          record(data.result);
          results.push(data.result);
          continue;
        }
        if (data.status) {
          const decisive = results.find(r => r.status === data.status);
          const message = results.map(r => r.browser + " · " + r.status).join("  /  ");
          display(data.status,message,decisive.step);
          $("timer").textContent = data.seconds.toFixed(2)+" s";
          $("summary").replaceChildren(data.report ? linkTo(data.report,"View comparison report →") :
            "Report could not be saved");
          $("summary").hidden = false;
          return;
        }
        step = data.step;
        display("Running",data.browser+" · "+steps[step].textContent+"…",step);
      }
    }
  } catch {
    display("Inconclusive","Connection lost. Check the local runner and reports before retrying.",step);
  } finally {
    clearInterval(timer);
    form.inert = false;
    busy = false;
    $("run").disabled = false;
    $("run").querySelector("span").textContent = "Run login test";
  }
};
async function setup() {
  const response = await fetch("catalog");
  const catalog = await response.json();
  sites = catalog.sites;
  for (const label of catalog.steps) {
    const item = document.createElement("li");
    item.textContent = label;
    steps.push(item);
    $("steps").append(item);
  }
  for (const [key,item] of Object.entries(sites)) {
    $("profile").add(new Option(item.name,key));
  }
  for (const [key,name] of Object.entries(catalog.browsers)) {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.name = "browsers";
    input.value = key;
    input.checked = key === "chrome";
    label.append(input,name);
    $("browsers").append(label);
  }
  configure(true);
  $("run").disabled = false;
}
if (location.protocol === "http:") setup().catch(() => {
  $("hint").textContent = "Could not load the website list. Restart the app.";
});
