// A small help assistant.  It picks the closest ready answer by the words
// typed.  Everything happens in the browser: nothing is sent or saved.
(function () {
  var data = document.getElementById("chat-data");
  if (!data) return;
  var answers = JSON.parse(data.textContent);
  var log = document.getElementById("chat-log");
  var form = document.getElementById("chat-form");
  var input = document.getElementById("chat-input");
  var ideas = document.getElementById("chat-ideas");
  var SKIP = " a an the is are do does i my me to of in on for how what who why can will it this that and or with be resume cv ";

  function words(text) {
    return (text.toLowerCase().match(/[a-z]+/g) || [])
      .filter(function (w) { return SKIP.indexOf(" " + w + " ") < 0; })
      .map(function (w) { return w.replace(/(ing|ed|es|s)$/, "") || w; });
  }

  function find(question) {
    var typed = words(question), best = null, top = 0;
    answers.forEach(function (item) {
      if (item.q.toLowerCase() === question.toLowerCase()) { best = item; top = 99; }
      var title = words(item.q), keys = words(item.k), score = 0;
      typed.forEach(function (word, i) {
        if (typed.indexOf(word) !== i) return;
        if (keys.indexOf(word) >= 0) score += 2;
        if (title.indexOf(word) >= 0) score += 1;
      });
      if (score > top) { top = score; best = item; }
    });
    return top >= 2 ? best : null;
  }

  function say(text, who) {
    var bubble = document.createElement("div");
    bubble.className = "bubble " + who;
    bubble.textContent = text;
    log.appendChild(bubble);
    log.scrollTop = log.scrollHeight;
  }

  function ask(question) {
    say(question, "me");
    var found = find(question);
    if (/^(hi|hello|hey|vanakkam)\b/i.test(question)) say("Hello. What would you like to know?", "bot");
    else if (/^(thanks|thank you)\b/i.test(question)) say("You are welcome.", "bot");
    else say(found ? found.a : "I do not know that one. I can answer questions about this site, such as scores, applying, uploads, privacy and company codes.", "bot");
  }

  answers.filter(function (item) { return item.suggest; }).slice(0, 4).forEach(function (item) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "idea";
    button.textContent = item.q;
    button.addEventListener("click", function () { ask(item.q); });
    ideas.appendChild(button);
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var question = input.value.trim();
    if (question) ask(question);
    input.value = "";
  });
})();
