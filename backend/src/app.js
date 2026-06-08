require("dotenv").config();
const express = require("express");
const cors = require("cors");
const { initDatabase, all, db } = require("./database/db");
const { seedDemoData, resetDemo } = require("./database/seedDemoData");
const { metrics } = require("./services/statistics.service");

initDatabase();
seedDemoData();

const app = express();
app.use(cors());
app.use(express.json({ limit: "20mb" }));
app.use(express.urlencoded({ extended: true }));

app.get("/api/health", (_req, res) => res.json({ ok: true, app: "Hipermaxi DMAIC", port: process.env.PORT || 3000 }));
app.post("/api/auth/login", (req, res) => {
  const user = db.prepare("SELECT id, usuario, nombre, rol, gestion FROM usuarios WHERE usuario = ? AND password = ?").get(req.body.usuario, req.body.password);
  if (!user) return res.status(401).json({ error: "Credenciales invalidas" });
  res.json({ token: "demo-token-qualitydata", user, empresa: db.prepare("SELECT * FROM empresa_demo LIMIT 1").get() });
});
app.get("/api/auth/demo", (_req, res) => res.json({
  usuario: "demo@textilquality.com",
  password: "demo123",
  empresa: db.prepare("SELECT * FROM empresa_demo LIMIT 1").get()
}));
app.get("/api/metrics", (req, res) => res.json(metrics(req.query.gestion || "2026")));
app.get("/api/dashboard", (req, res) => res.json(metrics(req.query.gestion || "2026")));
app.get("/api/analytics", (req, res) => res.json(metrics(req.query.gestion || "2026").charts));
app.post("/api/demo/load", (_req, res) => res.json(seedDemoData({ reset: false })));
app.post("/api/demo/clear", (_req, res) => {
  resetDemo();
  res.json({ ok: true });
});
app.post("/api/demo/restore", (_req, res) => res.json(seedDemoData({ reset: true })));

app.get("/api/dmaic/export", (_req, res) => res.json({
  empresa_demo: all("empresa_demo"),
  gestiones: all("gestiones"),
  etapas: all("etapas"),
  pedidos: all("pedidos"),
  fallas: all("fallas"),
  gastos: all("gastos"),
  control_calidad: all("control_calidad"),
  manual_preventivo: all("manual_preventivo")
}));

app.use("/api/pedidos", require("./routes/pedidos.routes"));
app.use("/api/etapas", require("./routes/etapas.routes"));
app.use("/api/fallas", require("./routes/fallas.routes"));
app.use("/api/gastos", require("./routes/gastos.routes"));
app.use("/api/manual_preventivo", require("./routes/generic.routes").crudRoutes("manual_preventivo"));
app.use("/api/control_calidad", require("./routes/generic.routes").crudRoutes("control_calidad"));
app.use("/api/gestiones", require("./routes/generic.routes").crudRoutes("gestiones"));

app.get("/api/:table", (req, res) => {
  const allowed = ["control_calidad", "manual_preventivo", "gestiones", "empresa_demo"];
  if (!allowed.includes(req.params.table)) return res.status(404).json({ error: "Modulo no encontrado" });
  res.json(db.prepare(`SELECT * FROM ${req.params.table} ORDER BY id DESC`).all());
});

module.exports = app;
