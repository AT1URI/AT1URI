(() => {
  const SVG_W = 1200;
  const SVG_H = 1980;

  const state = {
    data: null,
    unitMap: new Map(),
    paths: [],
    particles: [],
    activeFilter: "ALL",
    reducedMotion: window.matchMedia("(prefers-reduced-motion: reduce)").matches,
  };

  const els = {
    svgHost: document.getElementById("factory-svg-host"),
    canvas: document.getElementById("factory-canvas"),
    drawer: document.getElementById("inspector-drawer"),
    drawerTitle: document.getElementById("inspector-title"),
    drawerDesc: document.getElementById("inspector-desc"),
    drawerMeta: document.getElementById("inspector-meta"),
    drawerWorkflows: document.getElementById("inspector-workflows"),
    drawerLink: document.getElementById("inspector-link"),
    drawerClose: document.getElementById("inspector-close"),
    filterBtns: document.querySelectorAll(".btn-filter"),
  };

  function ciColor(ci) {
    switch (ci) {
      case "passing": return "#3fb950";
      case "failing": return "#d94848";
      case "warning": return "#d29922";
      case "running": return "#d4a843";
      default: return "#8b949e";
    }
  }

  function openInspector(unitName) {
    const unit = state.unitMap.get(unitName);
    if (!unit) return;

    els.drawerTitle.textContent = `${unit.name} [DIV ${unit.division}]`;
    els.drawerDesc.textContent = unit.description || unit.role;
    els.drawerMeta.innerHTML = `
      <div class="meta-box"><span class="meta-label">LANGUAGE</span>${unit.language}</div>
      <div class="meta-box"><span class="meta-label">CI STATUS</span><span style="color:${ciColor(unit.ci_state)}">${unit.ci_state.toUpperCase()}</span></div>
      <div class="meta-box"><span class="meta-label">WORKFLOWS</span>${unit.workflow_count}</div>
      <div class="meta-box"><span class="meta-label">STARS / RELEASE</span>★${unit.stars}${unit.latest_release ? " • " + unit.latest_release : ""}</div>
    `;

    if (unit.recent_runs && unit.recent_runs.length > 0) {
      els.drawerWorkflows.innerHTML = `<div style="color:#d4a843;margin-bottom:4px;">RECENT GITHUB ACTIONS RUNS</div>` +
        unit.recent_runs.map((r) =>
          `<div class="wf-item"><span>${r.name || "workflow"}</span><span style="color:${r.conclusion === "success" ? "#3fb950" : (r.conclusion === "failure" ? "#d94848" : "#d29922")}">${r.conclusion || r.status}</span></div>`
        ).join("");
    } else if (unit.workflows && unit.workflows.length > 0) {
      els.drawerWorkflows.innerHTML = `<div style="color:#d4a843;margin-bottom:4px;">CONFIGURED WORKFLOWS</div>` +
        unit.workflows.map((w) => `<div class="wf-item"><span>${w.name}</span><span>${w.state}</span></div>`).join("");
    } else {
      els.drawerWorkflows.innerHTML = `<div style="color:#8b949e;">No GitHub Actions workflows configured.</div>`;
    }

    els.drawerLink.href = unit.url;
    els.drawer.classList.add("open");
  }

  function applyFilter(filter) {
    state.activeFilter = filter;
    els.filterBtns.forEach((b) => b.classList.toggle("active", b.dataset.filter === filter));
    if (!state.data) return;

    for (const u of state.data.units) {
      const node = els.svgHost.querySelector(`#unit-${CSS.escape(u.name)}`);
      if (!node) continue;
      let visible = true;
      if (filter === "A" || filter === "B" || filter === "C") {
        visible = u.division === filter;
      } else if (filter === "FAILING") {
        visible = u.ci_state === "failing";
      }
      node.style.opacity = visible ? "1" : "0.18";
    }
  }

  function initCanvasEngine() {
    if (state.reducedMotion || !els.canvas) return;
    const svgPaths = els.svgHost.querySelectorAll(
      "#layer-architectural-links path, #layer-bottom-network path, #layer-ambient-network path"
    );
    state.paths = Array.from(svgPaths).map((p, idx) => ({
      el: p,
      len: p.getTotalLength(),
      color: idx % 5 === 0 ? "#e6edf3" : (idx % 3 === 0 ? "#b87333" : "#d4a843"),
    })).filter((p) => p.len > 20);

    // Seed 140 concurrent particles across the network
    const count = Math.min(140, Math.max(60, state.paths.length * 2));
    for (let i = 0; i < count; i++) {
      const pathIdx = i % state.paths.length;
      state.particles.push({
        pathIdx,
        t: Math.random(),
        speed: 0.12 + (i % 7) * 0.045,
        radius: 1.4 + (i % 3) * 0.7,
        burst: i % 11 === 0,
      });
    }

    const ctx = els.canvas.getContext("2d");
    let lastTs = performance.now();

    function resize() {
      const rect = els.canvas.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      els.canvas.width = Math.max(1, Math.floor(rect.width * dpr));
      els.canvas.height = Math.max(1, Math.floor(rect.height * dpr));
    }
    resize();
    window.addEventListener("resize", resize);

    function frame(now) {
      const dt = Math.min(0.05, (now - lastTs) / 1000);
      lastTs = now;

      const w = els.canvas.width;
      const h = els.canvas.height;
      const sx = w / SVG_W;
      const sy = h / SVG_H;

      ctx.clearRect(0, 0, w, h);

      for (const p of state.particles) {
        const track = state.paths[p.pathIdx];
        p.t += p.speed * dt;
        if (p.t >= 1) {
          p.t -= 1;
          // Occasionally jump to another path to simulate signal branching
          if (p.burst) {
            p.pathIdx = (p.pathIdx + 7) % state.paths.length;
          }
        }
        const pt = track.el.getPointAtLength(p.t * track.len);
        const cx = pt.x * sx;
        const cy = pt.y * sy;

        ctx.beginPath();
        ctx.arc(cx, cy, p.radius * (w / 1400 + 0.35), 0, Math.PI * 2);
        ctx.fillStyle = p.burst ? "#3fb950" : track.color;
        ctx.globalAlpha = p.burst ? 0.9 : 0.72;
        ctx.fill();
      }
      ctx.globalAlpha = 1;
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  async function boot() {
    const [dataRes, svgRes] = await Promise.all([
      fetch("assets/factory/factory-data.json"),
      fetch("assets/factory/factory.svg"),
    ]);
    state.data = await dataRes.json();
    for (const u of state.data.units) {
      state.unitMap.set(u.name, u);
    }
    els.svgHost.innerHTML = await svgRes.text();

    els.svgHost.querySelectorAll('g[id^="unit-"]').forEach((node) => {
      const name = node.id.replace(/^unit-/, "");
      node.addEventListener("click", () => openInspector(name));
    });

    const audioEl = document.getElementById("convergence-audio");
    const playBtn = els.svgHost.querySelector("#audio-play-btn");
    if (audioEl && playBtn) {
      const label = playBtn.querySelectorAll("text")[1];
      const togglePlay = () => {
        if (audioEl.paused) {
          audioEl.play().then(() => {
            if (label) label.textContent = "PAUSE";
          }).catch(() => {});
        } else {
          audioEl.pause();
          if (label) label.textContent = "PLAY";
        }
      };
      playBtn.addEventListener("click", togglePlay);

      if (new URLSearchParams(window.location.search).get("autoplay") === "1") {
        audioEl.play().then(() => {
          if (label) label.textContent = "PAUSE";
        }).catch(() => {
          const resumeOnce = () => {
            audioEl.play().then(() => {
              if (label) label.textContent = "PAUSE";
            }).catch(() => {});
            document.removeEventListener("pointerdown", resumeOnce);
          };
          document.addEventListener("pointerdown", resumeOnce);
        });
      }
    }

    els.drawerClose.addEventListener("click", () => els.drawer.classList.remove("open"));
    els.filterBtns.forEach((btn) => {
      btn.addEventListener("click", () => applyFilter(btn.dataset.filter));
    });

    initCanvasEngine();
  }

  boot().catch((err) => {
    console.error("Living Factory boot error:", err);
  });
})();
