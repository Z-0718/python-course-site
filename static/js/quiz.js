(function () {
  "use strict";

  var form = document.getElementById("quiz-form");
  if (!form) {
    return;
  }

  var total = Number(form.getAttribute("data-total") || 0);
  var duration = Number(form.getAttribute("data-duration") || 0);
  var isActive = form.getAttribute("data-active") === "1";

  var progressLabel = form.querySelector("[data-progress]");
  var bar = form.querySelector("[data-bar]");
  var timerLabel = form.querySelector("[data-timer]");
  var timerBox = timerLabel ? timerLabel.closest(".timer") : null;
  var submitButton = form.querySelector('button[type="submit"]');
  var submitted = false;

  function answeredCount() {
    var names = {};
    var checked = form.querySelectorAll('input[type="radio"]:checked');
    Array.prototype.forEach.call(checked, function (input) {
      names[input.name] = true;
    });
    var filled = form.querySelectorAll('input[type="text"]');
    Array.prototype.forEach.call(filled, function (input) {
      if (input.value.trim()) {
        names[input.name] = true;
      }
    });
    return Object.keys(names).length;
  }

  function updateProgress() {
    var count = answeredCount();
    if (progressLabel) {
      progressLabel.textContent = count + " / " + total;
    }
    if (bar) {
      bar.style.width = (total ? (count / total) * 100 : 0) + "%";
    }
  }

  form.addEventListener("change", updateProgress);
  form.addEventListener("input", updateProgress);
  updateProgress();

  form.addEventListener("submit", function (event) {
    if (submitted) {
      event.preventDefault();
      return;
    }

    if (isActive && total > 0) {
      var missing = total - answeredCount();
      if (missing > 0) {
        var ok = window.confirm(
          "还有 " + missing + " 道题未作答，确定要提交吗？"
        );
        if (!ok) {
          event.preventDefault();
          return;
        }
      }
    }

    submitted = true;
    if (submitButton) {
      submitButton.disabled = true;
      submitButton.textContent = "正在判分…";
    }
  });

  if (!isActive || !timerLabel || !duration) {
    return;
  }

  var remaining = duration * 60;

  function render() {
    var minutes = Math.floor(remaining / 60);
    var seconds = remaining % 60;
    timerLabel.textContent =
      String(minutes).padStart(2, "0") + ":" + String(seconds).padStart(2, "0");
    if (timerBox) {
      timerBox.classList.toggle("is-low", remaining <= 60);
    }
  }

  render();
  var timer = window.setInterval(function () {
    remaining -= 1;
    if (remaining <= 0) {
      remaining = 0;
      render();
      window.clearInterval(timer);
      if (!submitted) {
        submitted = true;
        if (submitButton) {
          submitButton.disabled = true;
        }
        window.showToast && window.showToast("时间到，正在自动提交");
        form.submit();
      }
      return;
    }
    render();
  }, 1000);
})();
