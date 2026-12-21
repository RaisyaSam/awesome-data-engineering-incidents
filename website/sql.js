// Each execution gets a fresh worker. No database, credentials or remote extensions.
export async function query(seed, sql) {
  if (
    !/^\s*(select|with|from|describe|show)\b/i.test(sql) ||
    sql.trim().replace(/;$/, "").includes(";")
  )
    throw Error(
      "Use a single read-only SELECT, WITH, SHOW or DESCRIBE statement.",
    );
  const duck = await import("./vendor/db.js");
  const worker = new Worker(new URL("./vendor/worker.js", import.meta.url));
  const db = new duck.AsyncDuckDB(new duck.VoidLogger(), worker);
  let timer;
  try {
    const work = async () => {
      await db.instantiate(new URL("./vendor/db.wasm", import.meta.url).href);
      const c = await db.connect();
      await c.query(
        "SET enable_external_access=false; SET memory_limit='128MB'; SET lock_configuration=true;",
      );
      await c.query(seed);
      const result = await c.query(
        "SELECT * FROM (" + sql.trim().replace(/;$/, "") + ") LIMIT 101",
      );
      const rows = Array.from({ length: result.numRows }, (_, i) =>
        result.schema.fields.map((field, j) => {
          const x = result.getChildAt(j).get(i);
          if (x == null) return "null";
          if (field.type.typeId === 8)
            return new Date(Number(x)).toISOString().slice(0, 10);
          if (field.type.typeId === 10)
            return new Date(Number(x))
              .toISOString()
              .slice(0, 19)
              .replace("T", " ");
          return String(x);
        }),
      );
      return {
        columns: result.schema.fields.map((f) => f.name),
        rows: rows.slice(0, 100),
        more: rows.length > 100,
      };
    };
    return await Promise.race([
      work(),
      new Promise((_, reject) => {
        timer = setTimeout(
          () => reject(Error("Time limit reached. Try a smaller query.")),
          20000,
        );
      }),
    ]);
  } finally {
    clearTimeout(timer);
    worker.terminate();
  }
}
