@extends('bilingual.layout.layoutDistributor')

<title>{{ __('Analysis History') }}</title>

@section('style')
    <style>
        .nav.active {
            background-color: rgb(22, 163, 74);
            color: #fff;
        }
    </style>
@endsection

@section('content')
    @php
        $ingredientResults = collect($product->ingredient_results ?? []);
        $halalCount = $ingredientResults->where('status', 'Halal')->count();
        $doubtfulCount = $ingredientResults->where('status', 'Doubtful')->count();
        $nonHalalCount = $ingredientResults->where('status', 'Non-Halal')->count();
    @endphp

    <section>
        <a href="{{ route('bi.distributor.analysis-history') }}" class="nav-back">🡰 {{ __('Back to Analysis History') }}</a><br>
        <p style="margin-top: 2%; margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Verification Result') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('AI analysis results for :name', ['name' => $product->product_name]) }}</p>

        @if (session('status'))
            <p role="status" style="color: #2D7A5F; font-weight: bold;">{{ __(session('status')) }}</p>
        @endif

        <div class="card-container">
            <div class="card" style="background-color: #F0AA50EE; border: 1px solid #ff8400;">
                <h2>{{ __($product->status) }}</h2>
                <p style="font-size: 20px; font-weight: bold;">{{ __('Requires Halal Authority Verification') }}</p>
                <p style="color: #333; font-size: 17px;">{{ __('This product contains ingredients that require expert review by halal certification staff before market analysis can proceed.') }}</p>
                @if ($product->status === 'Doubtful')
                    <form method="POST" action="{{ route('bi.distributor.analysis-history.verify', $product) }}">
                        @csrf
                        <button type="submit" class="verified">{{ __('Get Verified') }}</button>
                    </form>
                @else
                    <p style="font-size: 17px; font-weight: bold;">{{ __('Verification is in progress...') }}</p>
                @endif
            </div>
        </div>

        <div class="card-container3">
            <div class="card-container4">
                <div class="card2">
                    <h2 style="font-size: 21px;">{{ __('Ingredient Image') }}</h2>
                    <a href="{{ route('distributor.analysis-history.review.image', $product) }}" target="_blank" rel="noopener">
                        <img class="ingredient-image" src="{{ route('distributor.analysis-history.review.image', $product) }}" alt="{{ __('Ingredient Image') }}: {{ $product->product_name }}">
                    </a>
                </div>

                @include('bilingual.partials.ingredients')
            </div>

            <div class="card-container4">
                <div class="card" style="margin-top: 8%;">
                    <h2>{{ __('Total Ingredient Status') }}</h2>
                    <hr>
                    <dl class="product-details">
                        <dt>{{ $halalCount }}</dt>
                        <dd style="color: darkgreen">{{ __('Halal') }}</dd>

                        <dt>{{ $doubtfulCount }}</dt>
                        <dd style="color: darkorange">{{ __('Doubtful') }}</dd>

                        <dt>{{ $nonHalalCount }}</dt>
                        <dd style="color: darkred">{{ __('Non-Halal') }}</dd>
                    </dl>
                </div>

                <div class="card2" style="background-color: #B9B9B9; border: 1px solid #909090;">
                    <h2 style="text-align: center;">{{ __('What Happens Next?') }}</h2>
                    <hr>
                    <ol>
                        <li style="margin-bottom: 5%;">{{ __('Your product is added to the staff verification queue') }}</li>
                        <li style="margin-bottom: 5%;">{{ __('Expert reviews the doubtful ingredients') }}</li>
                        <li style="margin-bottom: 5%;">{{ __('You receive notification with verification decision') }}</li>
                        <li style="margin-bottom: 5%;">{{ __('If approved, market analysis becomes available') }}</li>
                    </ol>
                </div>
            </div>
        </div>
    </section>
@endsection
