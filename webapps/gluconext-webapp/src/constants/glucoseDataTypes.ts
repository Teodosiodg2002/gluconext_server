export const GLUCOSE_DATA_FILTER_OPTIONS = [
    {
        id: 0,
        code: "all",
        name: "Todas (glucosa y redondeada)",
    },
    {
        id: 1,
        code: "glucose",
        name: "Glucosa",
    },
    {
        id: 2,
        code: "glucose_rounded",
        name: "Glucosa redondeada",
    },
] as const;

export type GlucoseDataFilterRow = (typeof GLUCOSE_DATA_FILTER_OPTIONS)[number];

export type GlucoseDataFilterCode = GlucoseDataFilterRow["code"];

export function resolveGlucoseDataTypesForRequest(
    selected: GlucoseDataFilterCode
): string[] {
    if (selected === "all") {
        return ["glucose", "glucose_rounded"];
    }
    return [selected];
}
