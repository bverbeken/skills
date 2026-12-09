const READ_LIMIT = { timeout: 20 };
const LIST_IDS = {
  inbox: "TMInboxListSource",
  today: "TMTodayListSource",
  upcoming: "TMCalendarListSource",
  someday: "TMSomedayListSource",
};

function openRows(source) {
  const ids = source.id(READ_LIMIT);
  const names = source.name(READ_LIMIT);
  const statuses = source.status(READ_LIMIT);
  return ids
    .map((id, index) => ({ id, name: names[index], status: statuses[index] }))
    .filter((row) => row.status === "open")
    .map(({ id, name }) => ({ id, name }));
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
  projects: (app) =>
    openRows(app.projects).map((row) => ({ ...row, area: areaName(app.projects.byId(row.id)) })),
  todos: (app, place) => openRows(toDosIn(app, place)),
  tags: (app) => app.tags.name(READ_LIMIT),
  complete: (app, { id }) => {
    if (app.projects.byId(id).exists(READ_LIMIT)) return { error: `${id} is a project, not a to-do` };
    const toDo = app.toDos.byId(id);
    if (!toDo.exists(READ_LIMIT)) return { error: `No to-do with id ${id}` };
    toDo.status = "completed";
    return { name: toDo.name(READ_LIMIT), status: toDo.status(READ_LIMIT) };
  },
};

function run([operation, input]) {
  const app = Application("com.culturedcode.ThingsMac");
  return JSON.stringify(operations[operation](app, JSON.parse(input)));
}
