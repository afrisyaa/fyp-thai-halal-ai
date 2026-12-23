@extends('bilingual.layout.layoutApp')

@section('title', __('Dashboard'))
@section('subtitle', __('AI-powered halal product market intelligence'))

@section('action')
    <a class="button" href="{{ route('bi.distributor.upload-product') }}"><x-bi.icon name="up" />{{ __('Upload Product') }}</a>
@endsection

@section('content')
    @include('bilingual.partials.distributorStats')

    <div class="columns">
        <section class="card">
            <div class="card-head"><h2>{{ __('Recent Product Submissions') }}</h2></div>
            @forelse ($recentProducts as $product)
                <div class="row">
                    <div><b>{{ $product->product_name }}</b><small>{{ $product->created_at->format('d/m/Y') }}</small></div>
                    <x-bi.badge :status="$product->status" />
                </div>
            @empty
                <p class="empty">{{ __('No recent submissions yet.') }}</p>
            @endforelse
            <a class="more" href="{{ route('bi.distributor.analysis-history') }}">{{ __('View All History') }}</a>
        </section>

        <section class="card">
            <div class="card-head"><h2>{{ __('Products Under Review') }}</h2></div>
            @forelse ($verifyingProducts as $product)
                <div class="waiting">
                    <x-bi.icon name="clock" />
                    <div><b>{{ $product->product_name }}</b><span class="muted">{{ $product->created_at->format('d/m/Y') }}</span></div>
                </div>
            @empty
                <p class="empty">{{ __('No pending verifications.') }}</p>
            @endforelse
        </section>
    </div>
@endsection
