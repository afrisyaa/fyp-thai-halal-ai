@extends('layout.layoutStaff')

<title>Reviewed Products</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Reviewed Products</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">View verification history</p>


        <div class="card-container">
            <div class="card2">
                <h2>Review History</h2>
                <hr>
                @if($reviewed->isEmpty())
                    <p style="color: #757575; font-size: 17px;">No recent submissions yet.</p>
                @else
                    <table>
                        <tr>
                            <th>Product Name</th>
                            <th>Distributor Name</th>
                            <th>Company Name</th>
                            <th>Date Submitted</th>
                            <th>Date Reviewed</th>
                            <th>Status</th>
                            <th>Action</th>
                        </tr>
                        @foreach($reviewed as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ $product->user->company_name }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td>{{ $product->updated_at->format('d/m/Y') }}</td>
                            <td>{{ $product->status }}</td>
                            <td><a class="review-button" href="{{ route('staff.verification-queue.review', $product) }}">Review</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
        </div>
    </section>
@endsection