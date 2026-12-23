@extends('bilingual.layout.layoutResult')

@section('content')
    @php($nonHalal = collect($product->ingredient_results ?? [])->contains(fn ($item) => strtolower($item['status'] ?? '') === 'non-halal'))

    <section class="banner centre red">
        <span class="tile red"><x-bi.icon name="x" /></span>
        {{-- a product can also be rejected by the halal officer without a non-halal ingredient --}}
        <h2>{{ __($nonHalal ? 'Non-Halal' : 'Rejected') }}</h2>
        @if ($nonHalal)
            <h3>{{ __('Rejected') }}</h3>
        @endif
        <p>{{ __('Ingredient modification is required before proceed to market analysis access.') }}</p>
    </section>

    <div class="result">
        <div class="stack">
            @include('bilingual.partials.ingredients')
            @include('bilingual.partials.labelImage')
        </div>
        <div class="stack">
            @include('bilingual.partials.statusCount')
            @include('bilingual.partials.reviewerNote')
            <section class="card">
                <div class="card-head"><h2>{{ __('Note:') }}</h2></div>
                <div class="card-body stack" style="gap: 14px">
                    <p>{{ __('Marketability scores and market analysis are unavailable for rejected products.') }}</p>
                    <p>{{ __('Please reformulate the product to remove non-halal ingredients and resubmit for verification.') }}</p>
                </div>
            </section>
        </div>
    </div>
@endsection
