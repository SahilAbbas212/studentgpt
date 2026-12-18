// Login and logout reload the document so mounted providers never change owners.
let account;
try {
  account = JSON.parse(localStorage.getItem("user"))?.id;
} catch {
  localStorage.removeItem("user");
  localStorage.removeItem("token");
}
export function storageKey(name) {
  return "studentgpt:" + (account ?? "guest") + ":" + name;
}
window.addEventListener("storage", e => {
  if (e.key === "user" || e.key === "token" || e.key === null) window.location.reload();
});
