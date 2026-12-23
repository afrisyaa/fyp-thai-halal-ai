@extends('bilingual.layout.layoutResult')

@section('content')
    @include('bilingual.partials.messages')

    <section class="banner centre orange">
        <span class="tile orange"><x-bi.icon name="{{ $product->status === 'Doubtful' ? 'warn' : 'clock' }}" /></span>
        <h2>{{ __($product->status) }}</h2>
        <h3>{{ __('Requires Halal Authority Verification') }}</h3>
        <p>{{ __('This product contains ingredients that require expert review by halal certification staff before market analysis can proceed.') }}</p>
        @if ($product->status === 'Doubtful')
            <form method="POST" action="{{ route('bi.distributor.analysis-history.verify', $product) }}">
                @csrf
                <button type="submit" class="button orange">{{ __('Get Verified') }}</button>
            </form>
        @else
            <p><b>{{ __('Verification is in progress...') }}</b></p>
        @endif
    </section>

    <div class="result">
        <div class="stack">
            @include('bilingual.partials.ingredients')
            @include('bilingual.partials.labelImage')
        </div>
        <div class="stack">
            @include('bilingual.partials.statusCount')
            <section class="card">
                <div class="card-head"><h2>{{ __('What Happens Next?') }}</h2></div>
                <ol class="card-body steps" style="padding: 22px 24px">
                    <li>{{ __('Your product is added to the staff verification queue') }}</li>
                    <li>{{ __('Expert reviews the doubtful ingredients') }}</li>
                    <li>{{ __('You receive notification with verification decision') }}</li>
                    <li>{{ __('If approved, market analysis becomes available') }}</li>
                </ol>
            </section>
        </div>
    </div>
@endsection
