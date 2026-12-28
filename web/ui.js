"use strict";
const $ = id => document.getElementById(id);
const form = $("config");
const steps = document.querySelectorAll("li");
const screenPanel = document.querySelector(".screen");
const profile = () => form.elements.profile.value;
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
  const custom = profile() === "custom";
  const local = profile() === "practice";
  $("custom").hidden = !custom;
  $("url").readOnly = !custom;
  $("authorized").required = custom;
  $("error").required = custom && rejecting();
  $("optional").hidden = rejecting();
  reveal(false);
  if (changedSite) {
    $("authorized").checked = false;
    $("url").value = custom ? "" : local ? location.origin + "/practice" : "https://practicetestautomation.com/practice-test-login/";
    $("username").value = custom ? "" : local ? "tester" : "student";
    $("password").value = "";
  }
  if (!custom) {
    $("password").value = local
      ? (rejecting() ? "incorrect" : "practice123")
      : (rejecting() ? "incorrectPassword" : "Password123");
  }
  $("hint").textContent = custom ? "Use a dedicated test account. Reports omit credentials." :
    local ? "This simulated login stays on your device." : "Practice Test Automation · Use only the public demo account.";
}
form.onchange = event => {
  if (event.target.name === "profile") configure(true);
  if (event.target.name === "expected") configure(false);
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
function record({result,report}) {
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
  add("strong", result.site);
  add("small", (result.expected === "Accepted" ? "Expected sign-in" : "Expected rejection") + " · " + result.seconds + " s · " + result.when.slice(11));
  if (report) {
    const link = add("a","View report");
    link.href = report;
    link.target = "_blank";
    link.rel = "noopener";
  } else add("span", "Report could not be saved");
  $("rows").prepend(row);
}
form.onsubmit = async event => {
  event.preventDefault();
  if (busy) return;
  const req = Object.fromEntries(new FormData(form));
  req.authorized = $("authorized").checked;
  if (profile() === "custom") $("password").value = "";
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
  display("Running","Starting a clean Chrome session…",0);
  try {
    const response = await fetch("run", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(req)
    });
    req.password = "";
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
          const r = data.result;
          display(r.status,r.message,r.step);
          $("timer").textContent = r.seconds.toFixed(2)+" s";
          record(data);
          return;
        }
        step = data.step;
        display("Running",steps[step].textContent+"…",step);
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
if (location.protocol === "http:") {
  configure(true);
  $("run").disabled = false;
}
