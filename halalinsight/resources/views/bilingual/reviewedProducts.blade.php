@extends('bilingual.layout.layoutApp')

@section('title', __('Reviewed Products'))
@section('subtitle', __('View verification history'))

@section('content')
    <section class="card">
        <div class="card-head"><h2>{{ __('Review History') }}</h2></div>
        @if ($reviewed->isEmpty())
            <p class="empty">{{ __('No recent submissions yet.') }}</p>
        @else
            @include('bilingual.partials.reviewTable', ['products' => $reviewed, 'reviewed' => true])
        @endif
    </section>
@endsection
