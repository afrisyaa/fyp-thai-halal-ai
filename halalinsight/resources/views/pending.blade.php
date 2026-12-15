@extends('layout.layoutDistributor')

<title>Analysis History</title>

@section('style')
    <style>
        .nav.active {
            background-color: rgb(22, 163, 74);
            color: #fff;
        }
    </style>
@endsection

@section('content')
    <section>
        <a href="{{ route('distributor.analysis-history') }}" class="nav-back {{ request()->routeIs('distributor.analysis-history') ? 'active' : '' }}">🡰 Back to Analysis History</a><br>
        <p style="margin-top: 2%; margin-bottom: 0; font-size: 30px; font-weight: bold;">Verification Result</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">AI analysis results  for {{ $product->product_name }}</p>

        <div class="card-container">
            <div class="card" style="background-color: #B9B9B9; border: 1px solid #909090;">
                <h2>Pending</h2>
                <p style="font-size: 20px; font-weight: bold;">Requires Halal Authority Verification</p>
                <p style="color: #666; font-size: 17px;">This product does not yet have a final verification status. Please wait for further updates.</p>
            </div>
        </div>
    </section>
@endsection