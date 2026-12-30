export const ANALYTICS_TYPES = [
    {
        id: 0,
        code: "all",
        name: "Todas",
    },
    {
        id: 1,
        code: "glucose_mean",
        name: "Predicción de glucosa (media)",
    },
    {
        id: 2,
        code: "glucose_weight_linear",
        name: "Predicción de glucosa (lineal)",
    },
    {
        id: 3,
        code: "glucose_model",
        name: "Predicción de glucosa (modelo del paciente)",
    },
] as const;

// TFM (US #7, tarea #12): cómo se llama cada predicción en la web y de qué color es su línea.
// Los tres colores se distinguen también con daltonismo.
export const ANALYTICS_SERIES = [
    { code: "glucose_mean", label: "Media", color: "#0d9488" },
    { code: "glucose_weight_linear", label: "Lineal", color: "#eb6834" },
    { code: "glucose_model", label: "Modelo del paciente", color: "#4a3aa7" },
] as const;

export type AnalyticsTypeRow = (typeof ANALYTICS_TYPES)[number];

export type AnalyticsTypeCode = AnalyticsTypeRow["code"];

export function resolveAnalyticsTypesForRequest(
    selected: AnalyticsTypeCode
): string[] {
    if (selected === "all") {
        return ANALYTICS_SERIES.map((series) => series.code);
    }
    return [selected];
}
