@extends('bilingual.layout.layoutApp')

@section('title', __('Verification Queue'))
@section('subtitle', __('Review products waiting for halal verification'))

@section('content')
    @include('bilingual.partials.messages')

    <section class="card">
        <div class="card-head"><h2>{{ __('Queue') }}</h2><span class="badge orange">{{ $pendingVerification->count() }}</span></div>
        @if ($pendingVerification->isEmpty())
            <p class="empty">{{ __('No pending verifications.') }}</p>
        @else
            @include('bilingual.partials.reviewTable', ['products' => $pendingVerification])
        @endif
    </section>
@endsection
