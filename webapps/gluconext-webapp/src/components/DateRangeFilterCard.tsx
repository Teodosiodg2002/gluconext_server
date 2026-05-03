import type { ChangeEvent, ReactNode } from "react";

export type DateRangeFilterCardProps = {
    /** Base para `id` únicos (p. ej. `step-data`, `glucose-data`). */
    idPrefix: string;
    ariaLabel: string;
    startValue: string;
    endValue: string;
    onStartChange: (e: ChangeEvent<HTMLInputElement>) => void;
    onEndChange: (e: ChangeEvent<HTMLInputElement>) => void;
    /** Selectores adicionales (analítica, tipo de glucosa, …) a la izquierda en desktop. */
    extraControls?: ReactNode;
};

/**
 * Panel de filtros: cabecera «Filtros», opcionalmente controles extra, y rango de fechas.
 */
export function DateRangeFilterCard({
    idPrefix,
    ariaLabel,
    startValue,
    endValue,
    onStartChange,
    onEndChange,
    extraControls,
}: DateRangeFilterCardProps) {
    const startId = `${idPrefix}-range-start`;
    const endId = `${idPrefix}-range-end`;

    const dateFields = (
        <>
            <div>
                <label
                    htmlFor={startId}
                    className="block text-sm font-medium text-gray-700"
                >
                    Fecha y hora de inicio
                </label>
                <input
                    id={startId}
                    type="datetime-local"
                    value={startValue}
                    onChange={onStartChange}
                    className="mt-1.5 block w-full rounded-xl border border-gray-200 bg-gray-50/80 px-3 py-2.5 text-sm text-gray-900 shadow-inner transition focus:border-teal-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
                />
            </div>
            <div>
                <label
                    htmlFor={endId}
                    className="block text-sm font-medium text-gray-700"
                >
                    Fecha y hora de fin
                </label>
                <input
                    id={endId}
                    type="datetime-local"
                    value={endValue}
                    onChange={onEndChange}
                    className="mt-1.5 block w-full rounded-xl border border-gray-200 bg-gray-50/80 px-3 py-2.5 text-sm text-gray-900 shadow-inner transition focus:border-teal-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
                />
            </div>
        </>
    );

    return (
        <section
            aria-label={ariaLabel}
            className="mb-10 rounded-2xl border border-gray-200/90 bg-white p-5 shadow-sm ring-1 ring-gray-900/5 sm:p-6"
        >
            <div className="mb-5 flex items-center gap-2 border-b border-gray-100 pb-3">
                <i className="bi bi-sliders text-lg text-teal-700" aria-hidden />
                <h3 className="text-sm font-semibold tracking-wide text-gray-800">
                    Filtros
                </h3>
            </div>

            {extraControls ? (
                <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:gap-10">
                    <div className="w-full lg:max-w-xs lg:flex-shrink-0">
                        {extraControls}
                    </div>
                    <div className="grid min-w-0 flex-1 gap-5 sm:grid-cols-2">
                        {dateFields}
                    </div>
                </div>
            ) : (
                <div className="grid min-w-0 gap-5 sm:grid-cols-2 lg:max-w-3xl">
                    {dateFields}
                </div>
            )}
        </section>
    );
}
