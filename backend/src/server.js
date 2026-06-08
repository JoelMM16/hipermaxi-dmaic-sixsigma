const app = require("./app");

if (process.argv.includes("--check")) {
  console.log("Hipermaxi DMAIC backend listo.");
  process.exit(0);
}

const port = process.env.PORT || 3000;
app.listen(port, () => {
  console.log(`Hipermaxi DMAIC backend: http://localhost:${port}`);
});
