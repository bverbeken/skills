const READ_LIMIT = { timeout: 20 };
const LIST_IDS = {
  inbox: "TMInboxListSource",
  today: "TMTodayListSource",
  upcoming: "TMCalendarListSource",
  someday: "TMSomedayListSource",
  anytime: "TMNextListSource",
};

function day(value) {
  if (!value) return "";
  const local = new Date(value.getTime() - value.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

function localDate(isoDay) {
  const [year, month, dayOfMonth] = isoDay.split("-").map(Number);
  return new Date(year, month - 1, dayOfMonth);
}

function existingToDo(app, id) {
  const toDo = app.toDos.byId(id);
  if (!toDo.exists(READ_LIMIT)) throw new Error(`No to-do with id ${id}`);
  return toDo;
}

function changed(app, id, change) {
  try {
    const toDo = existingToDo(app, id);
    change(toDo);
    return { name: toDo.name(READ_LIMIT) };
  } catch (error) {
    return { error: error.message };
  }
}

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
  tagged: (app, { tag }) => {
    const toDos = app.tags.byName(tag).toDos;
    const ids = toDos.id(READ_LIMIT);
    const statuses = toDos.status(READ_LIMIT);
    return ids
      .map((id, index) => ({ id, status: statuses[index] }))
      .filter((row) => row.status === "open")
      .map(({ id }) => {
        const toDo = app.toDos.byId(id);
        const project = toDo.project(READ_LIMIT);
        return {
          id,
          name: toDo.name(READ_LIMIT),
          created: day(toDo.creationDate(READ_LIMIT)),
          project: project ? project.name(READ_LIMIT) : "",
        };
      });
  },
  activity: (app) =>
    openRows(app.projects).map(({ id }) => {
      const project = app.projects.byId(id);
      const toDos = project.toDos;
      const statuses = toDos.status(READ_LIMIT);
      const dates = toDos.modificationDate(READ_LIMIT).concat([project.creationDate(READ_LIMIT)]);
      const latest = dates.filter(Boolean).reduce((a, b) => (a > b ? a : b));
      return { id, open: statuses.filter((status) => status === "open").length, changed: day(latest) };
    }),
  "set-project": (app, { id, project }) =>
    changed(app, id, (toDo) => {
      toDo.project = app.projects.byId(project);
    }),
  schedule: (app, { id, date }) =>
    changed(app, id, (toDo) => {
      app.schedule(toDo, { for: localDate(date) });
    }),
  "set-deadline": (app, { id, date }) =>
    changed(app, id, (toDo) => {
      toDo.dueDate = localDate(date);
    }),
  cancel: (app, { id }) =>
    changed(app, id, (toDo) => {
      toDo.status = "canceled";
    }),
  "set-notes": (app, { id, notes }) => {
    const toDo = app.toDos.byId(id);
    if (!toDo.exists(READ_LIMIT)) return { error: `No to-do with id ${id}` };
    toDo.notes = notes;
    return { name: toDo.name(READ_LIMIT), notes: toDo.notes(READ_LIMIT) };
  },
  "complete-project": (app, { id }) => {
    const project = app.projects.byId(id);
    const open = project.toDos.status(READ_LIMIT).filter((status) => status === "open").length;
    if (open) return { name: project.name(READ_LIMIT), open };
    project.status = "completed";
    return { name: project.name(READ_LIMIT), status: project.status(READ_LIMIT) };
  },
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
