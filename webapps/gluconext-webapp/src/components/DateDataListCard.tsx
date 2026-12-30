type DataItem = {
    id: string;
    date: number;
    data: string;
    /** TFM (US #7, tarea #12): segunda línea, más pequeña (p. ej. de qué predicción sale). */
    detail?: string;
}

type DateDataListCardProps = {
    dataItems: DataItem[];
}

const DateDataListCard = ({ dataItems }: DateDataListCardProps) => {


    const formatDate = (timestamp: number) => {
        const date = typeof timestamp === 'number' ? new Date(timestamp) : new Date(timestamp);
        return date.toLocaleDateString('es-ES', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }

    return (
        <>
        {dataItems.length > 0 && (
            <div className="flex flex-col gap-2 text-left">
                {dataItems.map((item) => (
                    <div key={item.id} className="flex flex-row flex-wrap items-center gap-4 border-b border-gray-200/80 py-2 last:border-0">
                        <span className="text-xs font-medium text-gray-500">
                            {formatDate(item.date)}
                        </span>
                        <div className="text-sm text-gray-800">
                            {item.data}
                            {item.detail && (
                                <div className="mt-1 text-xs font-medium text-gray-500">
                                    {item.detail}
                                </div>
                            )}
                        </div>
                    </div>
                ))}
            </div>
        )}
        {dataItems.length === 0 && (
                <div className="text-gray-500">No hay datos en el período seleccionado</div>
        )}
        </>
    )
}

export default DateDataListCard;