@extends('bilingual.layout.layoutApp')

@section('title', __('Dashboard'))
@section('subtitle', __('Human-in-the-loop halal verification system'))

@section('content')
    <div class="stats">
        <x-bi.stat icon="clock" colour="orange" :number="$totalPending" :label="__('Pending Reviews')" />
        <x-bi.stat icon="ok" :number="Auth::user()->approved_products" :label="__('Approved Products')" />
        <x-bi.stat icon="x" colour="red" :number="Auth::user()->rejected_products" :label="__('Rejected Products')" />
    </div>

    <div class="stack">
        <section class="card">
            <div class="card-head">
                <h2>{{ __('Verification Queue') }}</h2>
                <a href="{{ route('bi.staff.verification-queue') }}">{{ __('View All') }}<x-bi.icon name="go" /></a>
            </div>
            @if ($pendingVerification->isEmpty())
                <p class="empty">{{ __('No pending verifications.') }}</p>
            @else
                @include('bilingual.partials.reviewTable', ['products' => $pendingVerification])
            @endif
        </section>

        <div class="columns">
            <section class="card">
                <div class="card-head"><h2>{{ __('Today\'s Activity') }}</h2></div>
                @forelse ($todayActivity as $product)
                    <div class="row">
                        <div>
                            <b><x-bi.product-name :product="$product" /></b>
                            <small>{{ $product->updated_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y H:i') }}</small>
                        </div>
                        <x-bi.badge :status="$product->status" />
                    </div>
                @empty
                    <p class="empty">{{ __('No products updated in the last 24 hours.') }}</p>
                @endforelse
            </section>

            <section class="card">
                <div class="card-head"><h2>{{ __('Weekly Performance') }}</h2></div>
                <dl class="card-body pairs">
                    <div><dt>{{ __('Reviews Completed') }}</dt><dd>{{ $weeklyUpdatedCount }} / 50</dd></div>
                    <span class="bar"><i style="width: {{ min($weeklyUpdatedCount, 50) * 2 }}%"></i></span>
                    <div><dt><x-bi.badge status="Approved" /></dt><dd>{{ $weeklyApproved }}</dd></div>
                    <div><dt><x-bi.badge status="Rejected" /></dt><dd>{{ $weeklyRejected }}</dd></div>
                </dl>
            </section>
        </div>
    </div>
@endsection
