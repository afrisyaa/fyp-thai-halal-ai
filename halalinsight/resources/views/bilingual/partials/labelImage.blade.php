@php($image = route('distributor.analysis-history.review.image', $product))
<section class="card">
    <div class="card-head"><h2>{{ __('Ingredient Image') }}</h2></div>
    <a class="label-photo" href="{{ $image }}" target="_blank" rel="noopener">
        <img src="{{ $image }}" alt="{{ __('Ingredient Image') }}: {{ $product->product_name }}">
    </a>
</section>
