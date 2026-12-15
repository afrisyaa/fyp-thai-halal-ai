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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Analysis History</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">View all your product verification records</p>

        <div class="card-container">
            <div class="card">
                <h2>{{ $totalSubmitted }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Total Submitted</p>
            </div>
            <div class="card">
                <h2>{{ $totalApproved }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Approved Products</p>
            </div>
            <div class="card">
                <h2>{{ $totalRejected }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Rejected Products</p>
            </div>
            <div class="card">
                <h2>{{ $totalDoubtful }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Doubtful Products</p>
            </div>
            <div class="card">
                <h2>{{ $totalVerifying }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Under Review</p>
            </div>
        </div>

        <div class="card-container">
            <div class="card2">
                <h2 style="font-size: 20px;">All Products</h2>
                <hr>

                <table>
                    <tr>
                        <th>Product Name</th>
                        <th>Category</th>
                        <th>Date Submitted</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                    @foreach($recentProducts as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->category }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td>{{ $product->status }}</td>
                            <td>
                                <form method="GET" action="{{ route('distributor.analysis-history.review', $product) }}">
                                    <button type="submit">Review</button>
                                </form>
                            </td>
                        </tr>
                    @endforeach
                </table>

            </div>
        </div>
    </section>
@endsection