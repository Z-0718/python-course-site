(function () {
  "use strict";

  var root = document.documentElement;
  var toast = document.getElementById("site-toast");
  var toastTimer = null;

  function showToast(message) {
    if (!toast) {
      return;
    }
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 2200);
  }

  window.showToast = showToast;

  /* ---------- 主题切换 ---------- */
  var themeButton = document.querySelector("[data-theme-toggle]");

  function syncThemeButton() {
    if (!themeButton) {
      return;
    }
    var isDark = root.getAttribute("data-theme") === "dark";
    themeButton.setAttribute("aria-label", isDark ? "切换到浅色主题" : "切换到深色主题");
    themeButton.setAttribute("title", isDark ? "切换到浅色主题" : "切换到深色主题");
    var icon = themeButton.querySelector("span");
    if (icon) {
      icon.textContent = isDark ? "☀" : "◐";
    }
  }

  if (themeButton) {
    themeButton.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try {
        localStorage.setItem("pycourse-theme", next);
      } catch (error) {
        /* 隐私模式下忽略存储失败 */
      }
      syncThemeButton();
    });
  }
  syncThemeButton();

  /* ---------- 移动端导航 ---------- */
  var navToggle = document.querySelector("[data-nav-toggle]");
  var nav = document.getElementById("site-nav");

  function closeNav() {
    if (!nav || !navToggle) {
      return;
    }
    nav.classList.remove("is-open");
    navToggle.setAttribute("aria-expanded", "false");
  }

  if (navToggle && nav) {
    navToggle.addEventListener("click", function () {
      var isOpen = nav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        closeNav();
      }
    });
    document.addEventListener("click", function (event) {
      if (!nav.classList.contains("is-open")) {
        return;
      }
      if (!nav.contains(event.target) && !navToggle.contains(event.target)) {
        closeNav();
      }
    });
  }

  /* ---------- 复制代码 ---------- */
  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-copy]");
    if (!button) {
      return;
    }
    var card = button.closest(".code-card");
    var code = card ? card.querySelector("code") : null;
    if (!code) {
      return;
    }
    var text = code.textContent || "";

    function done() {
      var original = button.textContent;
      button.textContent = "已复制";
      showToast("代码已复制到剪贴板");
      window.setTimeout(function () {
        button.textContent = original;
      }, 1600);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(function () {
        fallbackCopy(text, done);
      });
    } else {
      fallbackCopy(text, done);
    }
  });

  function fallbackCopy(text, done) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "readonly");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    try {
      document.execCommand("copy");
      done();
    } catch (error) {
      showToast("复制失败，请手动选择代码");
    }
    document.body.removeChild(area);
  }

  /* ---------- 目录高亮 ---------- */
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc > a[href^='#']"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var sections = tocLinks
      .map(function (link) {
        return document.getElementById(link.getAttribute("href").slice(1));
      })
      .filter(Boolean);

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) {
            return;
          }
          tocLinks.forEach(function (link) {
            link.classList.toggle(
              "is-active",
              link.getAttribute("href") === "#" + entry.target.id
            );
          });
        });
      },
      { rootMargin: "-90px 0px -65% 0px", threshold: 0.01 }
    );

    sections.forEach(function (section) {
      observer.observe(section);
    });
  }

  /* ---------- 选项选中态（兼容不支持 :has 的浏览器） ---------- */
  document.addEventListener("change", function (event) {
    var input = event.target;
    if (!input || input.type !== "radio") {
      return;
    }
    var group = document.querySelectorAll('input[type="radio"][name="' + input.name + '"]');
    Array.prototype.forEach.call(group, function (item) {
      var option = item.closest(".option");
      if (option) {
        option.classList.toggle("is-selected", item.checked);
      }
    });
  });
})();
