/* Bounded natural-language routing; deliberately not an LLM. */
(function(root) {
  function routeQuestion(value) {
    const q = String(value).toLowerCase().trim();
    if (!q || q.length > 300 || /\b(not|without|except|exclude|excluding|last|month|week|year|today|yesterday|trend|increase|decrease|why|predict|forecast|technician|resident|vendor|inventory|inspection|asset|category|hvac|plumbing|electrical|appliance|average|median|lowest|least|cheapest|fewest|compare|versus|daily|monthly|recent|closed|completed)\b|\bp-\d+\b|\d|\b(top|first)\s+(one|two|three|four|six|seven|eight|nine|ten)\b/.test(q)) return null;
    const topics = [];
    if (/\burgent\b|\bemergency\b|\bimmediate attention\b/.test(q)) topics.push("urgent");
    if (/\bcosts?\b|\bspend(?:ing)?\b|\bexpenses?\b/.test(q)) topics.push("cost");
    if (/\bbacklog\b|\bopen (?:work orders?|requests?)\b|\bunresolved (?:work orders?|requests?)\b/.test(q) && !topics.includes("urgent")) topics.push("backlog");
    return topics.length === 1 ? topics[0] : null;
  }
  if (typeof module === "object" && module.exports) module.exports = {routeQuestion};
  else root.routeQuestion = routeQuestion;
})(typeof window === "undefined" ? this : window);
