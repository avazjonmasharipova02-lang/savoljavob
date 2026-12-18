const API_URL = "/api/questions/";

function renderItem(question) {
  const row = el("article", "question");
  const stats = el("div", "stats");
  const answers = el("span", question.has_accepted ? "stat answers solved" : "stat answers");
  answers.append(el("b", "", question.answers_count), " javob");
  const views = el("span", "stat");
  views.append(el("b", "", question.views), " ko'rish");
  stats.append(answers, views);

  const tags = el("span", "tags");
  tags.append(...question.tags.map((name) => el("span", "tag", name)));
  const foot = el("div", "q-foot");
  foot.append(tags, el("span", "who", `${question.author} · ${dateText(question.created_at, false)}`));
  const body = el("div", "q-body");
  const text = question.body.length > 160 ? `${question.body.slice(0, 159)}…` : question.body;
  body.append(el("h2", "", question.title), el("p", "", text), foot);
  row.append(stats, body);
  return row;
}
