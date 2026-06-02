// Loads X (Twitter) widgets.js once and exposes a promise that resolves to the
// global `twttr` object. Subsequent callers reuse the same promise.

let loader_promise = null

export function load_twitter_widgets() {
  if (window.twttr && window.twttr.widgets) {
    return Promise.resolve(window.twttr)
  }
  if (loader_promise) return loader_promise

  loader_promise = new Promise((resolve, reject) => {
    const existing_script = document.getElementById('twitter-wjs')
    if (existing_script) {
      existing_script.addEventListener('load', () => resolve(window.twttr))
      existing_script.addEventListener('error', reject)
      return
    }
    const script = document.createElement('script')
    script.id = 'twitter-wjs'
    script.src = 'https://platform.twitter.com/widgets.js'
    script.async = true
    script.onload = () => resolve(window.twttr)
    script.onerror = reject
    document.body.appendChild(script)
  })
  return loader_promise
}
