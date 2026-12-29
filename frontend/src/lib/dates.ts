// The API sends plain dates such as "2027-01-31". Reading and formatting them in
// UTC keeps the day the same in every time zone.
const format = new Intl.DateTimeFormat("en", {
  dateStyle: "medium",
  timeZone: "UTC",
});

export function formatDate(date: string) {
  return format.format(new Date(date));
}

/** The Monday of the week that contains the given date. */
export function mondayOf(date: string) {
  const day = new Date(date);
  const daysSinceMonday = (day.getUTCDay() + 6) % 7;
  day.setUTCDate(day.getUTCDate() - daysSinceMonday);
  return day.toISOString().slice(0, 10);
}

/** Today in the browser's time zone, as "YYYY-MM-DD". */
export function today() {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}
