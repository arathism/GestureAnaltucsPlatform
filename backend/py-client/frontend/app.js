const API_URL = "http://localhost:5000/api/analytics";

async function loadAnalytics() {
  try {
    const res = await fetch(API_URL);
    const data = await res.json();

    document.getElementById("totalEvents").innerText = data.totalEvents;

    const list = document.getElementById("gestureList");
    list.innerHTML = "";

    data.gestureCounts.forEach((g) => {
      const li = document.createElement("li");
      li.innerText = `${g.gesture} → ${g.count}`;
      list.appendChild(li);
    });
  } catch (err) {
    console.error(err);
  }
}

loadAnalytics();
setInterval(loadAnalytics, 2000);
