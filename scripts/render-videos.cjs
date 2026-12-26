'use strict';
// Refresh the initial HTML snapshot from the saved list, preserving no-JS playback links.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const videos = require('../dist/videos.json');
const escape = value => String(value).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const date = new Intl.DateTimeFormat('ko-KR', {timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit'});
const label = video => video.publishedAt ? `${date.format(new Date(video.publishedAt))} 업로드` : video.category;
// 속성 순서와 상관없이 id로 태그를 찾아 속성 하나를 바꾼다.
const attr = (source, id, name, value) => {
  const tag = new RegExp(`<[a-z0-9]+\\b[^>]*\\bid="${id}"[^>]*>`);
  if (!tag.test(source)) throw new Error(`${id} not found`);
  return source.replace(tag, found => found.replace(new RegExp(`(\\s${name}=")[^"]*`), (_, before) => before + escape(value)));
};
let html = fs.readFileSync(path.join(root, 'dist/index.html'), 'utf8');
const items = videos.map((video, index) => `<li><button class="playlist-item" type="button" data-video-index="${index}" data-video-id="${escape(video.id)}" aria-pressed="${index === 0}"><span class="playlist-number">${String(index + 1).padStart(2, '0')}</span><span class="playlist-image"><img src="${escape(video.thumbnail)}" width="480" height="270" alt="" loading="lazy">${video.duration ? `<span>${escape(video.duration)}</span>` : ''}</span><span class="playlist-copy"><span>${escape(label(video))}</span><strong>${escape(video.title)}</strong></span></button></li>`).join('');
html = html.replace(/<ol class="playlist-items">[\s\S]*?<\/ol>/, `<ol class="playlist-items">${items}</ol>`)
  .replace(/(<h3 id="current-video-title">)[\s\S]*?(<\/h3>)/, (_, before, after) => `${before}${escape(videos[0].title)}${after}`)
  .replace(/(<p id="video-category">)[\s\S]*?(<\/p>)/, (_, before, after) => `${before}${escape(label(videos[0]))}${after}`)
  .replace(/(<span id="video-count">)[^<]+/, `$1영상 ${videos.length}편`)
  .replace(/(<span[^>]*\bid="video-status"[^>]*>)[^<]+/, `$1선택한 영상 1 / ${videos.length}`);
html = attr(html, 'play-video', 'aria-label', `${videos[0].title} 재생`);
html = attr(html, 'video-poster', 'src', videos[0].thumbnail);
html = attr(html, 'watch-youtube', 'href', `https://www.youtube.com/watch?v=${videos[0].id}`);
fs.writeFileSync(path.join(root, 'dist/index.html'), html);
console.log(`Rendered ${videos.length} saved videos.`);
