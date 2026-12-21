// What the scripts in A Dark Room's own index.html did, for Penguin Town's index.html in its place, and its saves.
//
// Penguin Town shows the game in a sandbox, where a page has no storage of its own. Penguin Town keeps what the game
// stores, so the game is given a stand-in for localStorage, filled from Penguin Town's copy before it starts. What the
// game writes goes back to Penguin Town, and clearing removes only the game's own things. Penguin Town also says when
// it closes the game, whose sounds then stop, and Esc closes it from here.
//
// Some lines come from the game's index.html, so this file is under the Mozilla Public License 2.0 too: see LICENSE.md.

/** Read by engine.js: no browser here is an old Internet Explorer. */
var oldIE = false

;(function () {
  var parent = window.parent
  var items = {}
  var has = function (key) {
    return Object.prototype.hasOwnProperty.call(items, key)
  }
  var ticket // from Penguin Town with the saves: a message sent just as the page reloads arrives without its sender
  var send = function (message) {
    message.ticket = ticket
    parent.postMessage(message, "*") // the sandbox gives this page no origin: Penguin Town checks the ticket, or for "load" the sender
  }

  // The game reads and writes its items as properties, such as localStorage.gameState, and clears them all.
  var storage = new Proxy(
    {},
    {
      get: function (_, key) {
        if (key === "clear")
          return function () {
            items = {}
            send({ kind: "clear" })
          }
        return typeof key === "string" && has(key) ? items[key] : undefined
      },
      set: function (_, key, value) {
        items[key] = String(value)
        send({ kind: "set", key: key, value: items[key] })
        return true
      },
    },
  )
  Object.defineProperty(window, "localStorage", { value: storage })

  // The game starts once the page is ready. It waits for what Penguin Town has kept, unless this page is on its own.
  if (parent !== window) {
    $.holdReady(true)
    var isHeld = true
    var isMuted = false
    window.addEventListener("message", function (event) {
      var data = event.data
      if (event.source !== parent || !data) return
      if (data.kind === "saved" && isHeld && typeof data.items === "object") {
        ticket = data.ticket
        for (var key in data.items) if (typeof data.items[key] === "string") items[key] = data.items[key]
        isHeld = false
        $.holdReady(false)
      }
      var sounds = window.AudioEngine && AudioEngine._audioContext
      if (data.kind === "hidden" && sounds && sounds.state === "running") {
        isMuted = true
        sounds.suspend()
      } else if (data.kind === "shown" && sounds && isMuted) {
        isMuted = false
        sounds.resume()
      }
    })
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") send({ kind: "close" })
    })
    send({ kind: "load" })
  }

  // The language from the address: Penguin Town puts the one the game chose last there.
  var lang = new URLSearchParams(location.search).get("lang")
  if (lang && lang !== "en" && Object.prototype.hasOwnProperty.call(langs, lang)) {
    document.write('<script src="lang/' + lang + '/strings.js"><\/script>')
    document.write('<link rel="stylesheet" type="text/css" href="lang/' + lang + '/main.css" />')
  }

  $(function () {
    $("#saveNotify").text(_("saved."))
  })
})()
