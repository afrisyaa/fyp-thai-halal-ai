@php($thaiNote = app()->getLocale() === 'th' ? app(\App\Services\ThaiTranslator::class)->cachedDetails($product)['note'] ?? null : null)
<section class="card">
    <div class="card-head"><h2>{{ __('Reviewer Note:') }}</h2></div>
    <div class="card-body stacked">
        @if (blank($product->note))
            <p class="muted">{{ __('No note available from reviewer.') }}</p>
        @elseif ($thaiNote)
            <p><span lang="th">{{ $thaiNote }}</span><small lang="en">{{ $product->note }}</small></p>
        @else
            <p id="officer-note" lang="en">{{ $product->note }}</p>
        @endif
    </div>
</section>
