// Set the Apps Script project to the existing Cloud project with Blogger API enabled.
const BLOG = '8046049236366466557';
const POSTS = 'https://www.googleapis.com/blogger/v3/blogs/' + BLOG + '/posts';
const FEED = 'https://ankitchauhan1794.github.io/fit-aur-tech-hindi/blogger-feed.json';

function api(url, options) {
  return JSON.parse(UrlFetchApp.fetch(url, Object.assign({}, options, {
    headers: {Authorization: 'Bearer ' + ScriptApp.getOAuthToken()}
  })).getContentText());
}

function install() {
  api(POSTS + '?view=ADMIN&maxResults=1');
  JSON.parse(UrlFetchApp.fetch(FEED).getContentText());
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'syncPosts')) {
    ScriptApp.newTrigger('syncPosts').timeBased().everyHours(1).create();
  }
}

function syncPosts() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  try {
    const state = PropertiesService.getScriptProperties();
    const articles = JSON.parse(UrlFetchApp.fetch(FEED).getContentText());
    for (const a of articles.sort((x, y) => x.date.localeCompare(y.date))) {
      const key = 'fit-tech-' + a.id;
      const saved = state.getProperty(key);
      if (saved && saved !== 'pending') continue;
      const query = '?view=ADMIN&labels=' + encodeURIComponent(key)
        + '&status=live&status=draft&status=scheduled&fetchBodies=false';
      const existing = (api(POSTS + query).items || [])[0];
      if (existing && existing.status === 'LIVE' && existing.url) {
        state.setProperty(key, existing.url);
        continue;
      }
      if (existing || saved === 'pending') {
        console.warn('Check ambiguous or unpublished post before retrying: ' + key);
        continue;
      }
      state.setProperty(key, 'pending');
      const response = api(POSTS + '?isDraft=false', {
        method: 'post', contentType: 'application/json', payload: JSON.stringify({
          kind: 'blogger#post', title: a.title, content: a.content,
          labels: [key, a.category === 'fitness' ? 'फिटनेस' : 'कंप्यूटर साइंस']
        })
      });
      if (!response.id || !response.url) throw new Error('Missing Blogger receipt: ' + key);
      const live = api(POSTS + '/' + response.id + '?view=ADMIN');
      if (live.status === 'LIVE' && live.url) state.setProperty(key, live.url);
    }
  } finally {
    lock.releaseLock();
  }
}
