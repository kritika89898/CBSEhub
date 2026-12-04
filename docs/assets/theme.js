(() => {
  const key = "cbse-study-hub-theme"
  const preference = window.matchMedia("(prefers-color-scheme: dark)")
  let saved
  try {
    saved = localStorage.getItem(key)
  } catch {
    saved = null
  }
  let explicit = saved === "dark" || saved === "light"
  let theme = explicit ? saved : preference.matches ? "dark" : "light"
  let button

  function apply(next) {
    theme = next
    document.documentElement.dataset.theme = next
    if (button) button.textContent = next === "dark" ? "Light mode" : "Dark mode"
  }

  apply(theme)
  preference.addEventListener("change", ({ matches }) => {
    if (!explicit) apply(matches ? "dark" : "light")
  })
  document.addEventListener("DOMContentLoaded", () => {
    button = document.querySelector(".theme-control")
    apply(theme)
    button.hidden = false
    button.addEventListener("click", () => {
      explicit = true
      apply(theme === "dark" ? "light" : "dark")
      try {
        localStorage.setItem(key, theme)
      } catch {
        // The current page still changes when browser storage is unavailable.
      }
    })
  })
})()

if (location.protocol === "file:") {
  document.addEventListener("DOMContentLoaded", () => {
    for (const link of document.querySelectorAll("a[href]")) {
      const url = new URL(link.href)
      if (url.protocol === "file:" && url.pathname.endsWith("/")) {
        url.pathname += "index.html"
        link.href = url.href
      }
    }
  })
}
