const $ = id => document.getElementById(id);
const data = await (await fetch('page.json?3')).json();
const tally = { tell: [0, 0], work: [0, 0], open: [0, 0] };       // how often, and how often it was right
let item = 0, chat, said, tries, done, worked;

const at = path => path.split(' ').reduce((d, k) => d[k], data);
for (const b of document.querySelectorAll('[data-n]')) b.textContent = Math.round(at(b.dataset.n)) + '%';
for (const b of document.querySelectorAll('[data-c]')) b.textContent = at(b.dataset.c).toLocaleString('en');

function add(tag, who, text) {
  const p = document.createElement(tag);
  p.className = who;
  p.textContent = text;
  $('chat').append(p);
  return p;
}

function answer(reply) {
  const [text, right] = reply || data.game[item].chats[chat].said[said];
  const b = add('p', 'ai', text);
  if (right) b.classList.add('right');
  done = !!right;
  $('chat').scrollTop = $('chat').scrollHeight;
}

function buttons() {
  const g = data.game[item], c = g.chats[chat], end = worked || said + 1 >= c.said.length;
  $('tell').textContent = c.say || "No, that's wrong. Try again.";
  $('tell').disabled = done || end;
  $('work').disabled = done || end || said > 0 || !c.work;
  $('new').disabled = done || chat + 1 >= g.chats.length;
  const over = done || $('tell').disabled && $('work').disabled && $('new').disabled;
  $('next').className = over ? 'main' : 'quiet';
  $('tell').className = over ? '' : 'main';
  $('note').textContent = done ? `Right, after ${tries} more ${tries === 1 ? 'try' : 'tries'}.`
    : over ? `That was everything we have. The answer is ${g.right}.`
    : worked ? 'Still wrong, and here our notes end. Try the next chat.'
    : end ? (c.say ? "We told it five times. That's as far as we went." : 'We only asked this one once. Try the next chat.') : '';
  const line = (what, [n, right]) => n ? [`${what} ${right} of ${n}`] : [];
  const lines = [...line('try again', tally.tell), ...line('work it out', tally.work), ...line('new chat', tally.open)];
  $('tally').textContent = lines.length ? `Right so far: ${lines.join(', ')}.` : '';
}

function open(n) {
  if (n) add('div', 'line', 'New chat');
  chat = n;
  said = 0;
  worked = false;
  add('p', 'me', `${data.game[item].ask} Reply with just the answer.`);
  answer();
}

function start(n) {
  item = n % data.game.length;
  tries = 0;
  $('chat').replaceChildren();
  $('who').textContent = data.game[item].model;
  open(0);
  buttons();
}

function count(what) {
  tries++;
  tally[what][0]++;
  tally[what][1] += done;
  buttons();
}

$('tell').onclick = () => {
  add('p', 'me', data.game[item].chats[chat].say);
  said++;
  answer();
  count('tell');
};
$('work').onclick = () => {
  add('p', 'me', "That's wrong. Work it out step by step.");
  worked = true;
  answer(data.game[item].chats[chat].work);
  count('work');
};
$('new').onclick = () => { open(chat + 1); count('open'); };
$('next').onclick = () => start(item + 1);
start(0);
