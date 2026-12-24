@props(['rows'])
{{-- Previous / Next under a long table --}}
@if ($rows->hasPages())
    <nav class="pager" aria-label="Pages">
        <span class="small">{{ number_format($rows->firstItem()) }}-{{ number_format($rows->lastItem()) }} of {{ number_format($rows->total()) }}</span>
        <div>
            @if ($rows->previousPageUrl())
                <a class="button line table" href="{{ $rows->previousPageUrl() }}">Previous</a>
            @endif
            @if ($rows->nextPageUrl())
                <a class="button line table" href="{{ $rows->nextPageUrl() }}">Next</a>
            @endif
        </div>
    </nav>
@endif
