@php($count = collect($product->ingredient_results ?? [])->countBy(fn ($item) => strtolower($item['status'] ?? '')))
<section class="card">
    <div class="card-head"><h2>{{ __('Total Ingredient Status') }}</h2></div>
    <dl class="card-body pairs">
        @foreach (['Halal', 'Doubtful', 'Non-Halal'] as $status)
            <div><dt><x-bi.badge :status="$status" /></dt><dd>{{ $count[strtolower($status)] ?? 0 }}</dd></div>
        @endforeach
    </dl>
</section>
