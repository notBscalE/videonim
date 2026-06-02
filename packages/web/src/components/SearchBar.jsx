export default function SearchBar({ value, onChange }) {
  return (
    <div className="searchbar">
      <input
        className="search"
        type="search"
        placeholder="Search by author or tag… (e.g. lucyreddev or funny)"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
      {value && (
        <button className="btn ghost" onClick={() => onChange('')}>
          Clear
        </button>
      )}
    </div>
  )
}
