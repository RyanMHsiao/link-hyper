// This is a component that contains the buttons to move the next and previous pages of a long list of query results
// This is implemented by keeping track of an offset, which can be changed using the buttons
// The function to react to that change of offset is passed as a prop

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
