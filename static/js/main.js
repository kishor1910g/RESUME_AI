// Ask before any destructive form is submitted.
document.querySelectorAll("form[data-confirm]").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (!window.confirm(form.dataset.confirm)) event.preventDefault();
  });
});

// Create Job: fill the form from a ready-made role.
document.querySelectorAll("[data-preset]").forEach(function (button) {
  button.addEventListener("click", function () {
    var values = JSON.parse(button.dataset.preset);
    Object.keys(values).forEach(function (name) {
      var field = document.querySelector("[name=" + name + "]");
      if (field) field.value = values[name];
    });
  });
});

// Results: search, group / skill / achievement buttons and sorting.
var search = document.getElementById("search");
if (search) {
  var chosen = { group: "", achievement: "", skill: "" };
  var apply = function () {
    var wanted = search.value.trim().toLowerCase();
    document.querySelectorAll(".candidate").forEach(function (row) {
      row.hidden = !row.dataset.search.includes(wanted)
        || (chosen.group !== "" && row.dataset.group !== chosen.group)
        || (chosen.skill !== "" && !row.dataset.skills.includes("|" + chosen.skill + "|"))
        || (chosen.achievement !== "" && !row.dataset.achievements.split(" ").includes(chosen.achievement));
    });
    document.querySelectorAll(".group, .tier").forEach(function (section) {
      section.hidden = !section.querySelector(".candidate:not([hidden])");
    });
  };
  search.addEventListener("input", apply);
  document.querySelectorAll("[data-filter]").forEach(function (button) {
    button.addEventListener("click", function () {
      var type = button.dataset.filter;
      chosen[type] = button.dataset.value;
      document.querySelectorAll("[data-filter=" + type + "]").forEach(function (other) {
        other.classList.toggle("active", other === button);
        other.setAttribute("aria-pressed", other === button);
      });
      apply();
    });
  });
  document.getElementById("sort").addEventListener("change", function (event) {
    var key = event.target.value === "achievements" ? "count" : event.target.value;
    var sign = key === "order" ? 1 : -1;
    document.querySelectorAll(".group").forEach(function (section) {
      Array.from(section.querySelectorAll(".candidate"))
        .sort(function (a, b) {
          return sign * (a.dataset[key] - b.dataset[key]) || a.dataset.order - b.dataset.order;
        })
        .forEach(function (row) { section.append(row); });
    });
  });
}

// Company list: search and industry buttons.
var companySearch = document.getElementById("company-search");
if (companySearch) {
  var industry = "";
  var filterCompanies = function () {
    var wanted = companySearch.value.trim().toLowerCase();
    document.querySelectorAll(".company-card").forEach(function (card) {
      card.hidden = !card.dataset.search.includes(wanted)
        || (industry !== "" && card.dataset.industryName !== industry);
    });
  };
  companySearch.addEventListener("input", filterCompanies);
  document.querySelectorAll("[data-industry]").forEach(function (button) {
    button.addEventListener("click", function () {
      industry = button.dataset.industry;
      document.querySelectorAll("[data-industry]").forEach(function (other) {
        other.classList.toggle("active", other === button);
      });
      filterCompanies();
    });
  });
}

// Upload: drag and drop, then one file at a time so progress is visible.
var uploadForm = document.getElementById("upload-form");
if (uploadForm) {
  var input = uploadForm.querySelector("input[type=file]");
  var drop = uploadForm.querySelector(".drop");
  ["dragover", "dragleave", "drop"].forEach(function (type) {
    drop.addEventListener(type, function (event) {
      event.preventDefault();
      drop.classList.toggle("over", type === "dragover");
      if (type === "drop") input.files = event.dataTransfer.files;
    });
  });
}
if (uploadForm && window.fetch) {
  uploadForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    var button = uploadForm.querySelector("button");
    var files = Array.from(input.files);
    var limit = Number(uploadForm.dataset.limit);
    if (files.length > limit) {
      window.alert("Choose at most " + limit + " files at a time.");
      return;
    }
    button.disabled = true;
    var list = document.getElementById("results-list");
    var bar = document.getElementById("progress-bar");
    var note = document.getElementById("progress-text");
    var counts = { ok: 0, skipped: 0, error: 0 };
    list.textContent = "";
    document.getElementById("progress-area").hidden = false;
    document.getElementById("results-panel").hidden = false;
    for (var i = 0; i < files.length; i++) {
      note.textContent = "Reading " + (i + 1) + " of " + files.length + ": " + files[i].name;
      var body = new FormData();
      body.append("csrf_token", uploadForm.querySelector("[name=csrf_token]").value);
      body.append("resume", files[i]);
      var result;
      try {
        var response = await fetch(uploadForm.dataset.one, { method: "POST", body: body });
        result = await response.json();
      } catch (error) {
        result = { file: files[i].name, status: "error", message: "Upload failed. Check the server window." };
      }
      counts[result.status] += 1;
      var item = document.createElement("li");
      item.className = "activity";
      var name = document.createElement("span");
      name.textContent = result.file || files[i].name;
      var message = document.createElement("span");
      message.className = "state-" + result.status;
      message.textContent = result.message;
      item.append(name, message);
      list.append(item);
      bar.style.width = ((i + 1) / files.length * 100) + "%";
    }
    note.textContent = "Done: " + counts.ok + " scored, " + counts.skipped + " skipped, " + counts.error + " failed.";
    button.disabled = false;
    input.value = "";
  });
}

// Show the "new company" boxes only when they are needed.
var picker = document.getElementById("company_id");
var extra = document.getElementById("new-company");
if (picker && extra) {
  var showExtra = function () {
    var needed = picker.value === "new";
    extra.hidden = !needed;
    extra.disabled = !needed;
  };
  picker.addEventListener("change", showExtra);
  showExtra();
}

// Stop a second click from sending the same form twice.
document.addEventListener("submit", function (event) {
  var form = event.target;
  if (event.defaultPrevented) return;
  if ("repeat" in form.dataset) return;  // downloads leave the page open
  if (form.dataset.sent) { event.preventDefault(); return; }
  if (form.method === "post") form.dataset.sent = "1";
});
window.addEventListener("pageshow", function () {
  document.querySelectorAll("form[data-sent]").forEach(function (form) {
    delete form.dataset.sent;
  });
});

// Day and dark mode.  The choice is remembered in this browser for a year.
(function () {
  var button = document.getElementById("theme-switch");
  var style = document.getElementById("theme-style");
  if (!button || !style) return;
  button.addEventListener("click", function () {
    var root = document.documentElement;
    var next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
    document.cookie = "theme=" + next + "; path=/; max-age=31536000; samesite=lax";
    var fresh = style.cloneNode();
    fresh.href = style.dataset[next];
    fresh.onload = function () {          // swap only when it is ready: no flash
      root.setAttribute("data-bs-theme", next);
      style.remove();
      style = fresh;
      document.dispatchEvent(new Event("themechange"));
    };
    style.after(fresh);
  });
})();
