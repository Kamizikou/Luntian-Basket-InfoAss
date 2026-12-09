(() => {
  const allowedSources = ["shop.html", "index.html", "login.html"];
  let source = "";
  try {
    source = new URL(document.referrer).pathname.split("/").pop().toLowerCase();
  } catch {
    // An empty or invalid referrer means this page was opened directly.
  }

  if (!allowedSources.includes(source)) {
    location.replace("shop.html");
  }
})();