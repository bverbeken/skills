const READ_LIMIT = { timeout: 20 };
const LIST_IDS = {
  inbox: "TMInboxListSource",
  today: "TMTodayListSource",
  upcoming: "TMCalendarListSource",
  someday: "TMSomedayListSource",
};

function openRows(source, withNotes) {
  const ids = source.id(READ_LIMIT);
  const names = source.name(READ_LIMIT);
  const statuses = source.status(READ_LIMIT);
  const notes = withNotes ? source.notes(READ_LIMIT) : [];
  return ids
    .map((id, index) => ({ id, name: names[index], status: statuses[index], notes: notes[index] }))
    .filter((row) => row.status === "open")
    .map(({ id, name, notes }) => (withNotes ? { id, name, notes } : { id, name }));
}

function repeatingTemplateIds(app) {
  const upcoming = app.lists.byId(LIST_IDS.upcoming).toDos;
  const ids = upcoming.id(READ_LIMIT);
  const starts = upcoming.activationDate(READ_LIMIT);
  const deadlines = upcoming.dueDate(READ_LIMIT);
  return new Set(ids.filter((id, index) => !starts[index] && !deadlines[index]));
}

function areaName(project) {
  const area = project.area(READ_LIMIT);
  return area ? area.name(READ_LIMIT) : "";
}

function toDosIn(app, place) {
  return place.project
    ? app.projects.byId(place.project).toDos
    : app.lists.byId(LIST_IDS[place.list]).toDos;
}

const operations = {
  projects: (app) => {
    const templates = repeatingTemplateIds(app);
    return openRows(app.projects).map((row) => ({
      ...row,
      area: areaName(app.projects.byId(row.id)),
      repeats: templates.has(row.id),
    }));
  },
  todos: (app, place) => {
    const templates = repeatingTemplateIds(app);
    return openRows(toDosIn(app, place), place.notes).map((row) => ({ ...row, repeats: templates.has(row.id) }));
  },
  tags: (app) => app.tags.name(READ_LIMIT),
  complete: (app, { id }) => {
    if (app.projects.byId(id).exists(READ_LIMIT)) return { error: `${id} is a project, not a to-do` };
    const toDo = app.toDos.byId(id);
    if (!toDo.exists(READ_LIMIT)) return { error: `No to-do with id ${id}` };
    if (repeatingTemplateIds(app).has(id)) return { name: toDo.name(READ_LIMIT), repeats: true };
    toDo.status = "completed";
    return { name: toDo.name(READ_LIMIT), status: toDo.status(READ_LIMIT) };
  },
};

function run([operation, input]) {
  const app = Application("com.culturedcode.ThingsMac");
  return JSON.stringify(operations[operation](app, JSON.parse(input)));
}
