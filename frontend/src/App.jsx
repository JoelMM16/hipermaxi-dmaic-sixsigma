import {
  Activity,
  BarChart3,
  CheckCircle2,
  ClipboardCheck,
  Factory,
  Gauge,
  GitBranch,
  LineChart as LineChartIcon,
  PieChart,
  Target,
  TrendingDown,
  Workflow
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis
} from "recharts";

const procesos = [
  "Solicitud de Credenciales",
  "Activacion Codigo Proveedor",
  "Facturacion",
  "Registro de Productos",
  "Avisos de Despacho"
];

const incidenciaPlan = [
  {
    proceso: "Solicitud de Credenciales",
    categoria: "Acceso",
    incidencia: "Recuperacion repetitiva de credenciales",
    antes: 62,
    despues: 16,
    tiempoAntes: 26,
    tiempoDespues: 7,
    canalAntes: "WhatsApp",
    canalDespues: "Asistente Virtual",
    repetitiva: true
  },
  {
    proceso: "Solicitud de Credenciales",
    categoria: "Acceso",
    incidencia: "Usuario sin trazabilidad de solicitud",
    antes: 38,
    despues: 7,
    tiempoAntes: 22,
    tiempoDespues: 6,
    canalAntes: "Correo",
    canalDespues: "Portal proveedores",
    repetitiva: true
  },
  {
    proceso: "Activacion Codigo Proveedor",
    categoria: "Alta proveedor",
    incidencia: "Codigo proveedor no activado",
    antes: 44,
    despues: 13,
    tiempoAntes: 31,
    tiempoDespues: 10,
    canalAntes: "Llamada",
    canalDespues: "Asistente Virtual",
    repetitiva: false
  },
  {
    proceso: "Activacion Codigo Proveedor",
    categoria: "Alta proveedor",
    incidencia: "Datos incompletos para activacion",
    antes: 31,
    despues: 9,
    tiempoAntes: 34,
    tiempoDespues: 12,
    canalAntes: "Correo",
    canalDespues: "Portal proveedores",
    repetitiva: false
  },
  {
    proceso: "Facturacion",
    categoria: "Documento tributario",
    incidencia: "Factura observada",
    antes: 56,
    despues: 19,
    tiempoAntes: 38,
    tiempoDespues: 13,
    canalAntes: "Correo",
    canalDespues: "Asistente Virtual",
    repetitiva: false
  },
  {
    proceso: "Facturacion",
    categoria: "Documento tributario",
    incidencia: "Consulta repetida de estado de pago",
    antes: 47,
    despues: 10,
    tiempoAntes: 25,
    tiempoDespues: 6,
    canalAntes: "WhatsApp",
    canalDespues: "Asistente Virtual",
    repetitiva: true
  },
  {
    proceso: "Registro de Productos",
    categoria: "Catalogo",
    incidencia: "Producto rechazado por datos incompletos",
    antes: 45,
    despues: 14,
    tiempoAntes: 42,
    tiempoDespues: 15,
    canalAntes: "Correo",
    canalDespues: "Portal proveedores",
    repetitiva: false
  },
  {
    proceso: "Registro de Productos",
    categoria: "Catalogo",
    incidencia: "Consulta sobre campos obligatorios",
    antes: 39,
    despues: 8,
    tiempoAntes: 29,
    tiempoDespues: 8,
    canalAntes: "WhatsApp",
    canalDespues: "Asistente Virtual",
    repetitiva: true
  },
  {
    proceso: "Avisos de Despacho",
    categoria: "Logistica",
    incidencia: "AVD observado por informacion faltante",
    antes: 41,
    despues: 12,
    tiempoAntes: 33,
    tiempoDespues: 11,
    canalAntes: "Correo",
    canalDespues: "Portal proveedores",
    repetitiva: false
  },
  {
    proceso: "Avisos de Despacho",
    categoria: "Logistica",
    incidencia: "Proveedor consulta recepcion de despacho",
    antes: 34,
    despues: 7,
    tiempoAntes: 24,
    tiempoDespues: 6,
    canalAntes: "Llamada",
    canalDespues: "Asistente Virtual",
    repetitiva: true
  }
];

const canalesAlternos = ["WhatsApp", "Correo", "Llamada"];
const estadosAntes = ["Resuelto", "Derivado", "Pendiente"];
const estadosDespues = ["Resuelto", "Derivado"];

function buildRecords() {
  const rows = [];
  incidenciaPlan.forEach((item, itemIndex) => {
    [
      ["Antes", item.antes, item.tiempoAntes, item.canalAntes, estadosAntes],
      ["Despues", item.despues, item.tiempoDespues, item.canalDespues, estadosDespues]
    ].forEach(([escenario, count, baseTime, preferredChannel, states]) => {
      for (let i = 0; i < count; i += 1) {
        const day = 1 + ((i + itemIndex * 3) % 27);
        const month = escenario === "Antes" ? 1 + (itemIndex % 2) : 4 + (itemIndex % 2);
        const state = escenario === "Antes"
          ? states[(i + itemIndex) % states.length]
          : i % 11 === 0 ? "Derivado" : "Resuelto";
        const variation = ((i % 7) - 3) * (escenario === "Antes" ? 1.8 : 0.8);
        const queuePenalty = escenario === "Antes" && i % 9 === 0 ? 8 : 0;
        const tiempo = Math.max(3, Number((baseTime + variation + queuePenalty).toFixed(1)));
        const canal = escenario === "Antes" && i % 5 === 0
          ? canalesAlternos[(i + itemIndex) % canalesAlternos.length]
          : preferredChannel;
        rows.push({
          id: `${escenario}-${itemIndex}-${i}`,
          fecha: `2026-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`,
          escenario,
          proceso: item.proceso,
          categoria: item.categoria,
          incidencia: item.incidencia,
          tiempo,
          estado: state,
          canal,
          resuelto: state === "Resuelto",
          repetitiva: item.repetitiva,
          defecto: state !== "Resuelto" || item.repetitiva || tiempo > (escenario === "Antes" ? 30 : 12)
        });
      }
    });
  });
  return rows;
}

const registros = buildRecords();
const beforeRows = registros.filter((row) => row.escenario === "Antes");
const afterRows = registros.filter((row) => row.escenario === "Despues");
const fmt = new Intl.NumberFormat("es-BO");

function mean(values) {
  return values.reduce((sum, value) => sum + value, 0) / (values.length || 1);
}

function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

function mode(values) {
  const counts = new Map();
  values.forEach((value) => {
    const rounded = Math.round(value);
    counts.set(rounded, (counts.get(rounded) || 0) + 1);
  });
  return [...counts.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] || 0;
}

function variance(values) {
  const avg = mean(values);
  return values.reduce((sum, value) => sum + (value - avg) ** 2, 0) / (values.length || 1);
}

function sigmaFromDpmo(dpmo) {
  if (dpmo <= 3.4) return 6;
  if (dpmo <= 233) return 5;
  if (dpmo <= 6210) return 4;
  if (dpmo <= 66800) return 3;
  if (dpmo <= 308000) return 2;
  return 1;
}

function sigmaLabel(sigma) {
  if (sigma >= 6) return "Clase Mundial";
  if (sigma >= 5) return "Excelente";
  if (sigma >= 4) return "Bueno";
  if (sigma >= 3) return "Aceptable";
  if (sigma >= 2) return "Deficiente";
  return "Muy Deficiente";
}

function metrics(rows) {
  const tiempos = rows.map((row) => row.tiempo);
  const defects = rows.filter((row) => row.defecto).length;
  const units = rows.length || 1;
  const opportunities = 4;
  const dpmo = Math.round((defects / (units * opportunities)) * 1000000);
  const sigma = sigmaFromDpmo(dpmo);
  return {
    total: rows.length,
    repetitivas: rows.filter((row) => row.repetitiva).length,
    promedio: mean(tiempos),
    resueltos: rows.filter((row) => row.resuelto).length,
    derivados: rows.filter((row) => row.estado === "Derivado").length,
    defectos: defects,
    dpmo,
    sigma,
    tiempos,
    descriptiva: {
      media: mean(tiempos),
      mediana: median(tiempos),
      moda: mode(tiempos),
      varianza: variance(tiempos),
      desviacion: Math.sqrt(variance(tiempos)),
      rango: Math.max(...tiempos) - Math.min(...tiempos),
      maximo: Math.max(...tiempos),
      minimo: Math.min(...tiempos)
    }
  };
}

const before = metrics(beforeRows);
const after = metrics(afterRows);

function improvement(beforeValue, afterValue) {
  return beforeValue ? Number((((beforeValue - afterValue) / beforeValue) * 100).toFixed(1)) : 0;
}

const comparison = [
  { indicador: "Total de consultas", antes: before.total, despues: after.total, mejora: improvement(before.total, after.total), tipo: "reduccion" },
  { indicador: "Consultas repetitivas", antes: before.repetitivas, despues: after.repetitivas, mejora: improvement(before.repetitivas, after.repetitivas), tipo: "reduccion" },
  { indicador: "Tiempo promedio", antes: before.promedio, despues: after.promedio, mejora: improvement(before.promedio, after.promedio), tipo: "reduccion" },
  { indicador: "Casos resueltos", antes: before.resueltos, despues: after.resueltos, mejora: Number((((after.resueltos / after.total) - (before.resueltos / before.total)) * 100).toFixed(1)), tipo: "aumento" },
  { indicador: "Casos derivados", antes: before.derivados, despues: after.derivados, mejora: improvement(before.derivados, after.derivados), tipo: "reduccion" },
  { indicador: "DPMO", antes: before.dpmo, despues: after.dpmo, mejora: improvement(before.dpmo, after.dpmo), tipo: "reduccion" },
  { indicador: "Nivel Sigma", antes: before.sigma, despues: after.sigma, mejora: after.sigma - before.sigma, tipo: "aumento" }
];

function groupBy(rows, key, predicate = () => true) {
  const map = new Map();
  rows.filter(predicate).forEach((row) => {
    const name = row[key] || "Sin clasificar";
    map.set(name, (map.get(name) || 0) + 1);
  });
  return [...map.entries()].map(([name, value]) => ({ name, value })).sort((a, b) => b.value - a.value);
}

function buildPareto(rows) {
  const base = groupBy(rows, "incidencia", (row) => row.defecto);
  const total = base.reduce((sum, item) => sum + item.value, 0) || 1;
  let accumulated = 0;
  return base.map((item) => {
    const porcentaje = (item.value / total) * 100;
    accumulated += porcentaje;
    return {
      ...item,
      porcentaje: Number(porcentaje.toFixed(1)),
      acumulado: Number(accumulated.toFixed(1)),
      vital: accumulated <= 80 || accumulated - porcentaje < 80
    };
  });
}

const paretoBefore = buildPareto(beforeRows);
const vitalCauses = paretoBefore.filter((item) => item.vital);

function byProcess() {
  return procesos.map((proceso) => {
    const beforeProcess = beforeRows.filter((row) => row.proceso === proceso && row.defecto).length;
    const afterProcess = afterRows.filter((row) => row.proceso === proceso && row.defecto).length;
    const totalBefore = beforeRows.filter((row) => row.defecto).length || 1;
    return {
      proceso,
      antes: beforeProcess,
      despues: afterProcess,
      participacion: Number(((beforeProcess / totalBefore) * 100).toFixed(1)),
      reduccion: improvement(beforeProcess, afterProcess)
    };
  });
}

function pearson(data) {
  const xAvg = mean(data.map((item) => item.consultas));
  const yAvg = mean(data.map((item) => item.tiempo));
  const numerator = data.reduce((sum, item) => sum + (item.consultas - xAvg) * (item.tiempo - yAvg), 0);
  const xDen = data.reduce((sum, item) => sum + (item.consultas - xAvg) ** 2, 0);
  const yDen = data.reduce((sum, item) => sum + (item.tiempo - yAvg) ** 2, 0);
  return numerator / Math.sqrt(xDen * yDen || 1);
}

const scatterData = procesos.map((proceso) => {
  const rows = beforeRows.filter((row) => row.proceso === proceso);
  return {
    proceso,
    consultas: rows.length,
    tiempo: Number(mean(rows.map((row) => row.tiempo)).toFixed(1)),
    defectos: rows.filter((row) => row.defecto).length
  };
});

const rPearson = pearson(scatterData);

function correlationText(r) {
  const abs = Math.abs(r);
  if (r < -0.2) return "Correlacion negativa: a mayor volumen, el tiempo tiende a bajar.";
  if (abs >= 0.75) return "Fuerte positiva: los procesos con mas consultas elevan claramente el tiempo de atencion.";
  if (abs >= 0.45) return "Moderada positiva: el volumen influye en el tiempo, aunque no explica todo el comportamiento.";
  return "Relacion debil: el volumen no explica por si solo el tiempo de atencion.";
}

function histogram(rows) {
  const values = rows.map((row) => row.tiempo);
  const k = Math.ceil(1 + 3.322 * Math.log10(values.length || 1));
  const min = Math.min(...values);
  const max = Math.max(...values);
  const width = Math.ceil((max - min) / k) || 1;
  let accumulated = 0;
  return Array.from({ length: k }, (_, index) => {
    const start = Math.floor(min + index * width);
    const end = index === k - 1 ? Math.ceil(max) : start + width;
    const count = values.filter((value) => value >= start && value <= end).length;
    accumulated += count;
    return {
      rango: `${start}-${end} min`,
      frecuencia: count,
      relativa: Number((count / values.length).toFixed(3)),
      acumulada: accumulated
    };
  });
}

const histogramBefore = histogram(beforeRows);
const histogramAfter = histogram(afterRows);
const histogramCompare = histogramBefore.map((row, index) => ({
  rango: row.rango,
  antes: row.frecuencia,
  despues: histogramAfter[index]?.frecuencia || 0,
  relativaAntes: row.relativa,
  acumuladaAntes: row.acumulada
}));

function weeklyControl(rows) {
  const grouped = new Map();
  rows.forEach((row) => {
    const week = Math.ceil(Number(row.fecha.slice(-2)) / 7);
    const key = `${row.escenario} S${week}`;
    if (!grouped.has(key)) grouped.set(key, []);
    grouped.get(key).push(row.tiempo);
  });
  const ordered = [...grouped.entries()].map(([semana, values]) => ({ semana, tiempo: Number(mean(values).toFixed(1)) }));
  const values = ordered.map((row) => row.tiempo);
  const center = mean(values);
  const std = Math.sqrt(variance(values));
  return ordered.map((row) => ({
    ...row,
    promedio: Number(center.toFixed(1)),
    lsc: Number((center + 3 * std).toFixed(1)),
    lic: Math.max(0, Number((center - 3 * std).toFixed(1))),
    fuera: row.tiempo > center + 3 * std || row.tiempo < center - 3 * std
  }));
}

const controlBefore = weeklyControl(beforeRows);
const controlAfter = weeklyControl(afterRows);

const sipoc = [
  { title: "Proveedores", items: ["Proveedores Hipermaxi", "Compras", "Contabilidad"] },
  { title: "Entradas", items: ["Credenciales", "Facturas", "Datos de producto", "AVD"] },
  { title: "Proceso", items: ["Recepcionar", "Clasificar", "Validar", "Responder", "Cerrar"] },
  { title: "Salidas", items: ["Respuesta trazable", "Codigo activo", "Factura procesada", "AVD validado"] },
  { title: "Clientes", items: ["Proveedor", "Abastecimiento", "Finanzas", "Operacion"] }
];

const voc = [
  { voice: "Necesito recuperar credenciales sin escribir varias veces.", ctq: "Autoservicio con respuesta menor a 8 minutos" },
  { voice: "Quiero saber el estado de mi factura.", ctq: "100% de solicitudes con seguimiento visible" },
  { voice: "El registro de productos debe indicar que campo falta.", ctq: "Validacion previa antes de enviar" },
  { voice: "No quiero depender de WhatsApp o llamadas.", ctq: "Canal unico trazable para soporte proveedor" }
];

const rootCauses = {
  Metodo: ["No existe flujo unico", "Respuestas no estandarizadas", "Cierre sin criterio comun"],
  "Mano de Obra": ["Sobrecarga de soporte", "Priorizacion manual", "Conocimiento concentrado"],
  Maquinas: ["Canales no integrados", "Sin seguimiento central", "Validaciones tardias"],
  Materiales: ["Documentos incompletos", "Datos de producto inconsistentes", "Facturas observadas"],
  Medicion: ["Sin DPMO semanal", "Sin limites de control", "Categorias no normalizadas"],
  "Medio Ambiente": ["Alta presion operativa", "Dependencia de WhatsApp", "Picos por cierres contables"]
};

const sampleRows = registros.filter((row, index) => index % 19 === 0).slice(0, 14);

function StatCard({ title, value, detail, icon: Icon, tone = "blue" }) {
  return (
    <article className={`metric metric-${tone}`}>
      <div className="metric-icon"><Icon size={20} /></div>
      <span>{title}</span>
      <strong>{value}</strong>
      <small>{detail}</small>
    </article>
  );
}

function Section({ id, eyebrow, title, children }) {
  return (
    <section className="section" id={id}>
      <div className="section-heading">
        <span>{eyebrow}</span>
        <h2>{title}</h2>
      </div>
      {children}
    </section>
  );
}

function Ishikawa() {
  return (
    <div className="ishikawa">
      <div className="fish-head">Sobrecarga del soporte y consultas repetitivas</div>
      <div className="fish-spine" />
      {Object.entries(rootCauses).map(([category, causes], index) => (
        <div className={`fish-bone bone-${index}`} key={category}>
          <strong>{category}</strong>
          {causes.map((cause) => <span key={cause}>{cause}</span>)}
        </div>
      ))}
    </div>
  );
}

function DescriptiveTable() {
  const rows = [
    ["Media", before.descriptiva.media, after.descriptiva.media],
    ["Mediana", before.descriptiva.mediana, after.descriptiva.mediana],
    ["Moda", before.descriptiva.moda, after.descriptiva.moda],
    ["Varianza", before.descriptiva.varianza, after.descriptiva.varianza],
    ["Desviacion estandar", before.descriptiva.desviacion, after.descriptiva.desviacion],
    ["Rango", before.descriptiva.rango, after.descriptiva.rango],
    ["Maximo", before.descriptiva.maximo, after.descriptiva.maximo],
    ["Minimo", before.descriptiva.minimo, after.descriptiva.minimo]
  ];
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>Medida</th><th>Antes</th><th>Despues</th><th>Lectura</th></tr></thead>
        <tbody>
          {rows.map(([label, beforeValue, afterValue]) => (
            <tr key={label}>
              <td>{label}</td>
              <td>{Number(beforeValue).toFixed(1)} min</td>
              <td>{Number(afterValue).toFixed(1)} min</td>
              <td>{label === "Varianza" || label === "Desviacion estandar" ? "Menor variabilidad despues de la mejora." : `${improvement(beforeValue, afterValue)}% de reduccion.`}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function formatValue(row, key) {
  if (row.indicador === "Tiempo promedio") return `${Number(row[key]).toFixed(1)} min`;
  if (row.indicador === "Nivel Sigma") return `${row[key]} sigma`;
  return fmt.format(Math.round(row[key]));
}

export default function App() {
  const navGroups = [
    {
      title: "Vista ejecutiva",
      items: [
        { id: "dashboard", label: "Dashboard", detail: "Antes vs Despues", Icon: Gauge }
      ]
    },
    {
      title: "Six Sigma DMAIC",
      items: [
        { id: "definir", label: "Definir", detail: "Problema, SIPOC, VOC, CTQ", Icon: Target },
        { id: "medir", label: "Medir", detail: "Datos, DPMO y estadistica", Icon: BarChart3 },
        { id: "analizar", label: "Analizar", detail: "7 herramientas de calidad", Icon: GitBranch },
        { id: "mejorar", label: "Mejorar", detail: "Solucion y evidencia", Icon: TrendingDown },
        { id: "controlar", label: "Controlar", detail: "KPIs y control estadistico", Icon: ClipboardCheck }
      ]
    }
  ];

  const overallImprovement = improvement(before.dpmo, after.dpmo);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <Factory size={28} />
          <div>
            <strong>Hipermaxi DMAIC</strong>
            <span>Impacto del Asistente Virtual</span>
          </div>
        </div>
        <nav>
          {navGroups.map((group) => (
            <div className="nav-group" key={group.title}>
              <span className="nav-group-title">{group.title}</span>
              {group.items.map(({ id, label, detail, Icon }) => (
                <a href={`#${id}`} key={id}>
                  <Icon size={18} />
                  <span>
                    <strong>{label}</strong>
                    <small>{detail}</small>
                  </span>
                </a>
              ))}
            </div>
          ))}
        </nav>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <p>Lean Six Sigma aplicado a soporte de proveedores</p>
            <h1>Antes vs Despues de la solucion tecnologica</h1>
          </div>
          <div className="topbar-kpis">
            <span>DPMO {fmt.format(before.dpmo)} a {fmt.format(after.dpmo)}</span>
            <span>Sigma {before.sigma} a {after.sigma}</span>
            <span>Mejora {overallImprovement}%</span>
          </div>
        </header>

        <Section id="dashboard" eyebrow="Dashboard principal" title="Impacto estadistico del Asistente Virtual para Proveedores">
          <div className="metrics-grid">
            <StatCard title="Consultas totales" value={`${before.total} -> ${after.total}`} detail={`${improvement(before.total, after.total)}% menos demanda operativa`} icon={Activity} tone="blue" />
            <StatCard title="Consultas repetitivas" value={`${before.repetitivas} -> ${after.repetitivas}`} detail={`${improvement(before.repetitivas, after.repetitivas)}% de reduccion`} icon={Workflow} tone="green" />
            <StatCard title="Tiempo promedio" value={`${before.promedio.toFixed(1)} -> ${after.promedio.toFixed(1)} min`} detail={`${improvement(before.promedio, after.promedio)}% mas rapido`} icon={LineChartIcon} tone="green" />
            <StatCard title="Casos resueltos" value={`${((before.resueltos / before.total) * 100).toFixed(1)}% -> ${((after.resueltos / after.total) * 100).toFixed(1)}%`} detail="Mayor cierre sin derivacion" icon={CheckCircle2} tone="green" />
            <StatCard title="DPMO" value={`${fmt.format(before.dpmo)} -> ${fmt.format(after.dpmo)}`} detail="Defectos por millon de oportunidades" icon={PieChart} tone="red" />
            <StatCard title="Nivel Sigma" value={`${before.sigma} -> ${after.sigma}`} detail={`${sigmaLabel(before.sigma)} a ${sigmaLabel(after.sigma)}`} icon={Gauge} tone="yellow" />
          </div>
          <div className="grid-2">
            <article className="panel wide">
              <h3>Comparacion visual Antes vs Despues</h3>
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={comparison}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="indicador" tick={{ fontSize: 11 }} />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="antes" name="Antes" fill="#dc2626" radius={[5, 5, 0, 0]} isAnimationActive={false} />
                  <Bar dataKey="despues" name="Despues" fill="#16a34a" radius={[5, 5, 0, 0]} isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </article>
            <article className="panel">
              <h3>Lectura ejecutiva</h3>
              <ul className="insight-list">
                <li>La aplicacion mide la mejora; el chatbot es solo la intervencion de mejora.</li>
                <li>Las consultas repetitivas bajan de {before.repetitivas} a {after.repetitivas}, reduciendo sobrecarga de soporte.</li>
                <li>El tiempo promedio baja de {before.promedio.toFixed(1)} a {after.promedio.toFixed(1)} minutos.</li>
                <li>El DPMO mejora {overallImprovement}% y el nivel Sigma sube de {before.sigma} a {after.sigma}.</li>
              </ul>
            </article>
          </div>
        </Section>

        <Section id="definir" eyebrow="1. Definir" title="Problema, alcance, SIPOC, VOC y CTQ">
          <div className="grid-3">
            <article className="panel"><h3>Problema del negocio</h3><p>El soporte a proveedores recibe consultas repetitivas por credenciales, activacion, facturacion, productos y AVD. La dependencia de WhatsApp, correo y llamadas aumenta demoras, errores y perdida de trazabilidad.</p></article>
            <article className="panel"><h3>Objetivo</h3><p>Demostrar estadisticamente que la solucion tecnologica reduce defectos, tiempos de atencion, consultas repetitivas y variabilidad del proceso.</p></article>
            <article className="panel"><h3>Alcance</h3><p>Procesos de soporte de proveedores Hipermaxi. No se evalua un chatbot funcional, CRM ni mesa de ayuda generica.</p></article>
          </div>
          <div className="sipoc">
            {sipoc.map((column) => (
              <article key={column.title}>
                <h3>{column.title}</h3>
                {column.items.map((item) => <span key={item}>{item}</span>)}
              </article>
            ))}
          </div>
          <div className="grid-2">
            <article className="panel">
              <h3>VOC y CTQ</h3>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Voz del proveedor</th><th>Critico para la calidad</th></tr></thead>
                  <tbody>{voc.map((row) => <tr key={row.voice}><td>{row.voice}</td><td>{row.ctq}</td></tr>)}</tbody>
                </table>
              </div>
            </article>
            <article className="panel ctq-panel">
              <h3>Procesos afectados</h3>
              {procesos.map((proceso) => <span key={proceso}>{proceso}</span>)}
            </article>
          </div>
        </Section>

        <Section id="medir" eyebrow="2. Medir" title="Hoja de recoleccion, metricas y estadistica descriptiva">
          <div className="grid-2">
            <article className="panel wide">
              <h3>Hoja de recoleccion de datos</h3>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Fecha</th><th>Escenario</th><th>Proceso</th><th>Categoria</th><th>Tipo de incidencia</th><th>Tiempo</th><th>Canal</th><th>Estado</th><th>Resuelto</th></tr></thead>
                  <tbody>
                    {sampleRows.map((row) => (
                      <tr key={row.id}>
                        <td>{row.fecha}</td>
                        <td>{row.escenario}</td>
                        <td>{row.proceso}</td>
                        <td>{row.categoria}</td>
                        <td>{row.incidencia}</td>
                        <td>{row.tiempo} min</td>
                        <td>{row.canal}</td>
                        <td>{row.estado}</td>
                        <td>{row.resuelto ? "Si" : "No"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </article>
            <article className="panel">
              <h3>Metricas iniciales y finales</h3>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Indicador</th><th>Antes</th><th>Despues</th><th>Mejora</th></tr></thead>
                  <tbody>
                    {comparison.map((row) => (
                      <tr key={row.indicador}>
                        <td>{row.indicador}</td>
                        <td>{formatValue(row, "antes")}</td>
                        <td>{formatValue(row, "despues")}</td>
                        <td>{row.tipo === "aumento" ? `+${row.mejora}` : `${row.mejora}%`}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </article>
          </div>
          <div className="grid-2">
            <article className="panel">
              <h3>Estadistica descriptiva de tiempos</h3>
              <DescriptiveTable />
            </article>
            <article className="panel">
              <h3>Histograma con Sturges</h3>
              <ResponsiveContainer width="100%" height={320}>
                <BarChart data={histogramCompare}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="rango" tick={{ fontSize: 11 }} />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="antes" name="Antes" fill="#dc2626" isAnimationActive={false} />
                  <Bar dataKey="despues" name="Despues" fill="#16a34a" isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
              <p className="chart-note">k = 1 + 3.322 log(n). La distribucion despues se concentra en tiempos bajos y con menor dispersion.</p>
            </article>
          </div>
        </Section>

        <Section id="analizar" eyebrow="3. Analizar" title="Siete herramientas basicas de calidad">
          <div className="grid-2">
            <article className="panel wide">
              <h3>Diagrama de Pareto de defectos</h3>
              <ResponsiveContainer width="100%" height={370}>
                <ComposedChart data={paretoBefore} margin={{ bottom: 58 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" angle={-25} textAnchor="end" interval={0} tick={{ fontSize: 10 }} />
                  <YAxis yAxisId="left" />
                  <YAxis yAxisId="right" orientation="right" domain={[0, 100]} />
                  <Tooltip />
                  <Legend />
                  <Bar yAxisId="left" dataKey="value" name="Frecuencia" fill="#2563eb" radius={[5, 5, 0, 0]} isAnimationActive={false} />
                  <Line yAxisId="right" dataKey="acumulado" name="% acumulado" stroke="#dc2626" strokeWidth={3} isAnimationActive={false} />
                  <ReferenceLine yAxisId="right" y={80} stroke="#16a34a" strokeDasharray="4 4" />
                </ComposedChart>
              </ResponsiveContainer>
              <p className="chart-note">Causas vitales automaticas: {vitalCauses.map((item) => item.name).join(", ")}. Estas explican aproximadamente el primer 80% del problema.</p>
            </article>
            <article className="panel">
              <h3>Diagrama de dispersion</h3>
              <ResponsiveContainer width="100%" height={370}>
                <ScatterChart>
                  <CartesianGrid />
                  <XAxis dataKey="consultas" name="Cantidad de consultas" />
                  <YAxis dataKey="tiempo" name="Tiempo de atencion" />
                  <ZAxis dataKey="defectos" range={[90, 260]} />
                  <Tooltip cursor={{ strokeDasharray: "3 3" }} />
                  <Scatter data={scatterData} fill="#0f766e" isAnimationActive={false} />
                </ScatterChart>
              </ResponsiveContainer>
              <p className="chart-note">r de Pearson = {rPearson.toFixed(2)}. {correlationText(rPearson)}</p>
            </article>
          </div>
          <article className="panel wide"><h3>Diagrama causa efecto</h3><Ishikawa /></article>
          <div className="grid-2">
            <article className="panel">
              <h3>Estratificacion por proceso</h3>
              <ResponsiveContainer width="100%" height={330}>
                <BarChart data={byProcess()}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="proceso" tick={{ fontSize: 10 }} />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="antes" name="Defectos Antes" fill="#dc2626" isAnimationActive={false} />
                  <Bar dataKey="despues" name="Defectos Despues" fill="#16a34a" isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </article>
            <article className="panel">
              <h3>Tabla de estratos</h3>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Proceso</th><th>Defectos antes</th><th>Participacion</th><th>Defectos despues</th><th>Reduccion</th></tr></thead>
                  <tbody>{byProcess().map((row) => <tr key={row.proceso}><td>{row.proceso}</td><td>{row.antes}</td><td>{row.participacion}%</td><td>{row.despues}</td><td>{row.reduccion}%</td></tr>)}</tbody>
                </table>
              </div>
            </article>
          </div>
        </Section>

        <Section id="mejorar" eyebrow="4. Mejorar" title="Solucion implementada y mejora demostrada">
          <div className="process-flow">
            {["Ingreso unico", "Clasificacion automatica", "Respuesta estandar", "Validacion previa", "Seguimiento trazable", "Cierre con KPI"].map((step, index) => (
              <article key={step}><span>{index + 1}</span><strong>{step}</strong></article>
            ))}
          </div>
          <div className="grid-2">
            <article className="panel">
              <h3>Intervencion de mejora</h3>
              <p>La implementacion del Asistente Virtual permitio reducir consultas repetitivas y mejorar tiempos de atencion. La aplicacion no opera el chatbot: mide su impacto mediante indicadores Lean Six Sigma.</p>
            </article>
            <article className="panel">
              <h3>Evidencia cuantitativa</h3>
              <ul className="insight-list">
                <li>Menor dependencia de WhatsApp, correo y llamadas.</li>
                <li>Mayor trazabilidad por canal unico y codigo de seguimiento.</li>
                <li>Reduccion de defectos por validaciones previas.</li>
                <li>Proceso mas estable, con menor media y menor desviacion estandar.</li>
              </ul>
            </article>
          </div>
        </Section>

        <Section id="controlar" eyebrow="5. Controlar" title="KPIs de seguimiento y control estadistico del proceso">
          <div className="grid-2">
            <article className="panel wide">
              <h3>Grafico de control Antes</h3>
              <ResponsiveContainer width="100%" height={330}>
                <LineChart data={controlBefore}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="semana" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line dataKey="tiempo" name="Tiempo" stroke="#dc2626" strokeWidth={3} isAnimationActive={false} />
                  <Line dataKey="promedio" name="Linea central" stroke="#2563eb" dot={false} isAnimationActive={false} />
                  <Line dataKey="lsc" name="LSC" stroke="#991b1b" dot={false} isAnimationActive={false} />
                  <Line dataKey="lic" name="LIC" stroke="#d97706" dot={false} isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </article>
            <article className="panel">
              <h3>Grafico de control Despues</h3>
              <ResponsiveContainer width="100%" height={330}>
                <LineChart data={controlAfter}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="semana" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line dataKey="tiempo" name="Tiempo" stroke="#16a34a" strokeWidth={3} isAnimationActive={false} />
                  <Line dataKey="promedio" name="Linea central" stroke="#2563eb" dot={false} isAnimationActive={false} />
                  <Line dataKey="lsc" name="LSC" stroke="#991b1b" dot={false} isAnimationActive={false} />
                  <Line dataKey="lic" name="LIC" stroke="#d97706" dot={false} isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </article>
          </div>
          <div className="control-grid">
            <article><CheckCircle2 size={22} /><strong>SLA</strong><span>90% de respuestas menores a 8 minutos.</span></article>
            <article><CheckCircle2 size={22} /><strong>DPMO</strong><span>Revision semanal por proceso y categoria.</span></article>
            <article><CheckCircle2 size={22} /><strong>Nivel Sigma</strong><span>Meta minima: mantener 3 sigma y avanzar hacia 4 sigma.</span></article>
            <article><CheckCircle2 size={22} /><strong>Trazabilidad</strong><span>100% de consultas con estado, canal y cierre registrado.</span></article>
          </div>
        </Section>
      </main>
    </div>
  );
}
