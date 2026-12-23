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
    <section>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Analysis History') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('View all your product verification records') }}</p>

        <div class="card-container">
            <div class="card">
                <h2>{{ $totalSubmitted }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Total Submitted') }}</p>
            </div>
            <div class="card">
                <h2>{{ $totalApproved }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Approved Products') }}</p>
            </div>
            <div class="card">
                <h2>{{ $totalRejected }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Rejected Products') }}</p>
            </div>
            <div class="card">
                <h2>{{ $totalDoubtful }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Doubtful Products') }}</p>
            </div>
            <div class="card">
                <h2>{{ $totalVerifying }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Under Review') }}</p>
            </div>
        </div>

        <div class="card-container">
            <div class="card2">
                <h2 style="font-size: 20px;">{{ __('All Products') }}</h2>
                <hr>

                <table>
                    <tr>
                        <th>{{ __('Product Name') }}</th>
                        <th>{{ __('Category') }}</th>
                        <th>{{ __('Date Submitted') }}</th>
                        <th>{{ __('Status') }}</th>
                        <th>{{ __('Action') }}</th>
                    </tr>
                    @foreach($recentProducts as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->category ? __($product->category) : '' }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td>{{ __($product->status) }}</td>
                            <td>
                                <form method="GET" action="{{ route('bi.distributor.analysis-history.review', $product) }}">
                                    <button type="submit">{{ __('Review') }}</button>
                                </form>
                            </td>
                        </tr>
                    @endforeach
                </table>

            </div>
        </div>
    </section>
@endsection
