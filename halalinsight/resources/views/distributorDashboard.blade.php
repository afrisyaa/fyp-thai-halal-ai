@extends('layout.layoutDistributor')

<title>Dashboard - Distributor</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-family: 'Brush Script MT', cursive;">Welcome back, {{ Auth::user()->first_name }}!</p>
        <br><br>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Dashboard</p>
        <p style="font-size: 17px; font-weight: normal; color: #666; margin-top: 1%;">AI-powered halal product market intelligence</p>
    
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
                <h2 style="font-size: 20px;">Recent Product Submissions</h2>
                <hr>
                @if($recentProducts->isEmpty())
                    <p style="color: #757575; font-size: 17px;">No recent submissions yet.</p>
                @else
                    <table>
                        <tr>
                            <th>Product Name</th>
                            <th>Status</th>
                        </tr>
                        @foreach($recentProducts as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->status }}</td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
            <div class="card2">
                <h2 style="font-size: 20px;">Products Under Review</h2>
                <hr>
                @if($verifyingProducts->isEmpty())
                    <p style="color: #757575; font-size: 17px;">No pending verifications.</p>
                @else
                    <ol style="padding-left: 25px; margin: 8px 0 0; color: #575757; font-size: 15px; line-height: 1.8;">
                        @foreach($verifyingProducts as $product)
                            <li>{{ $product->product_name }}</li>
                        @endforeach
                    </ol>
                @endif
            </div>
        </div>
    </section>
@endsection