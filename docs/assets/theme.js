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
    if (button) button.title = button.ariaLabel = next === "dark" ? "Light mode" : "Dark mode"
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


document.addEventListener("DOMContentLoaded", () => {
  const menu = document.querySelector(".menu")
  const mobile = matchMedia("(max-width: 54rem)")
  const adjust = () => { menu.open = !mobile.matches }
  adjust()
  mobile.addEventListener("change", adjust)
  menu.addEventListener("keydown", event => {
    if (mobile.matches && event.key === "Escape") {
      menu.open = false
      menu.querySelector("summary").focus()
    }
  })

  const search = document.querySelector(".search input")
  if (search) {
    search.parentElement.hidden = false
    const groups = document.querySelectorAll(".results")
    const empty = document.querySelector(".empty")
    function filter() {
      const query = search.value.trim().toLowerCase()
      let matches = 0
      for (const group of groups) {
        let count = 0
        for (const row of group.querySelectorAll(".row")) {
          const item = row.closest(".chapter") || row
          item.hidden = !row.textContent.toLowerCase().includes(query)
          if (!item.hidden) count++
        }
        group.hidden = count === 0
        matches += count
      }
      empty.hidden = matches > 0
    }
    search.addEventListener("input", filter)
    window.addEventListener("pageshow", filter)
    document.addEventListener("keydown", event => {
      if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey &&
          event.target !== search && search.getClientRects().length) {
        event.preventDefault()
        search.focus()
      }
    })
  }

  const tabs = document.querySelectorAll(".tabs a")
  if (tabs.length) {
    function selectPanel() {
      const active = location.hash === "#sample" && tabs.length > 1 ? "#sample" : "#chapters"
      for (const tab of tabs) {
        document.querySelector(tab.hash).hidden = tab.hash !== active
        if (tab.hash === active) tab.setAttribute("aria-current", "true")
        else tab.removeAttribute("aria-current")
      }
    }
    for (const tab of tabs) {
      tab.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
        event.preventDefault()
        history.replaceState(null, "", tab.hash)
        selectPanel()
      })
    }
    window.addEventListener("hashchange", selectPanel)
    selectPanel()
  }
})
