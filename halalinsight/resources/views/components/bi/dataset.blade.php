@props(['title', 'rows', 'action', 'columns'])
{{-- Dataset page: the table on the left (slot), upload a new CSV on the right --}}
<div class="result">
    <section class="card">
        <div class="card-head">
            <h2>{{ $title }}</h2>
            <span class="badge grey">{{ number_format($rows->total()) }} records</span>
        </div>
        @if ($rows->isEmpty())
            <p class="empty">No records found.</p>
        @else
            <div class="table-wrap"><table>{{ $slot }}</table></div>
            <x-bi.pager :rows="$rows" />
        @endif
    </section>

    <section class="card">
        <div class="card-head"><h2>Replace dataset</h2></div>
        <form class="card-body" method="POST" action="{{ $action }}" enctype="multipart/form-data" onsubmit="return confirm('Replace all current records with this file?')">
            @csrf
            <div class="drop">
                <span class="tile"><x-bi.icon name="up" /></span>
                <h3 id="file-name">Choose a CSV file</h3>
                <input id="dataset" name="dataset" type="file" accept=".csv,text/csv" aria-label="CSV file" required onchange="document.getElementById('file-name').textContent = this.files[0]?.name ?? 'Choose a CSV file'">
            </div>
            <p class="small" style="margin-top: 12px;">CSV columns: {{ $columns }}</p>
            <p class="warning">This replaces all current records.</p>
            <button class="button wide" type="submit"><x-bi.icon name="up" />Upload CSV</button>
        </form>
    </section>
</div>
