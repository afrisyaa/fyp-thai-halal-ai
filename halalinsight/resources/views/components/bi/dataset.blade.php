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
            {{-- the table scrolls inside this box, the next 50 rows load near the bottom --}}
            <div class="table-wrap scroll" id="rows" data-next="{{ $rows->nextPageUrl() }}" data-total="{{ $rows->total() }}" tabindex="0" role="region" aria-label="{{ $title }}">
                <table>{{ $slot }}</table>
            </div>
            <p class="pager small" id="rows-count" role="status">Showing {{ number_format($rows->lastItem()) }} of {{ number_format($rows->total()) }}</p>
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

<script>
    (() => {
        const box = document.getElementById('rows');
        if (!box) return;
        const body = box.querySelector('tbody');
        const count = document.getElementById('rows-count');
        const total = Number(box.dataset.total);
        let next = box.dataset.next;
        let loading = false;

        const loadMore = async () => {
            if (loading || !next || box.scrollTop + box.clientHeight < box.scrollHeight - 600) return;
            loading = true;
            try {
                // only the path is used, so it also works when the site is opened from another address
                const url = new URL(next, location.href);
                const response = await fetch(url.pathname + url.search);
                if (!response.ok) throw new Error(response.status);
                const page = new DOMParser().parseFromString(await response.text(), 'text/html').getElementById('rows');
                // skip the heading row
                body.append(...[...page.querySelectorAll('tr')].slice(1));
                next = page.dataset.next;
                count.textContent = `Showing ${(body.rows.length - 1).toLocaleString('en')} of ${total.toLocaleString('en')}`;
                loading = false;
                loadMore();
            } catch {
                loading = false;
                count.textContent = 'Could not load more records. Scroll again to retry.';
            }
        };

        box.addEventListener('scroll', loadMore);
        loadMore();
    })();
</script>
