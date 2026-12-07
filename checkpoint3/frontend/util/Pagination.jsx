export default function Pagination({ offset, isLast, pageSize = 10, onOffsetChange }) {
    return (
        <div>
            <button
                type="button"
                disabled={offset === 0}
                onClick={() => onOffsetChange(Math.max(0, offset - pageSize))}
            >
                Previous
            </button>
            <button
                type="button"
                disabled={isLast}
                onClick={() => onOffsetChange(offset + pageSize)}
            >
                Next
            </button>
        </div>
    );
}
