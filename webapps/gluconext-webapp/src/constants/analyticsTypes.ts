export const ANALYTICS_TYPES = [
    {
        id: 0,
        code: "all",
        name: "Todas (media y lineal)",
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
] as const;

export type AnalyticsTypeRow = (typeof ANALYTICS_TYPES)[number];

export type AnalyticsTypeCode = AnalyticsTypeRow["code"];

export function resolveAnalyticsTypesForRequest(
    selected: AnalyticsTypeCode
): string[] {
    if (selected === "all") {
        return ["glucose_mean", "glucose_weight_linear"];
    }
    return [selected];
}
