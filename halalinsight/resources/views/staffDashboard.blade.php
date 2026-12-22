@extends('layout.layoutStaff')

<title>Dashboard - Staff</title>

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
        <p style="font-size: 17px; color: #666; margin-top: 1%;">Human-in-the-loop halal verification system</p>

        <div class="card-container">
            <div class="card">
                <h2>{{ $totalPending }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Pending Reviews</p>
            </div>
            <div class="card">
                <h2>{{ Auth::user()->approved_products }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Approved Products</p>
            </div>
            <div class="card">
                <h2>{{ Auth::user()->rejected_products }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">Rejected Products</p>
            </div>
        </div>
        

        <div class="card-container">
            <div class="card2">
                <h2 style="font-size: 20px;">Verification Queue</h2>
                <hr>

                @if($pendingVerification->isEmpty())
                    <p style="color: #757575; font-size: 17px;">No recent submissions yet.</p>
                @else
                    <table>
                        <tr>
                            <th>Product Name</th>
                            <th>Distributor Name</th>
                            <th>Company Name</th>
                            <th>Date Submitted</th>
                            <th>Action</th>
                        </tr>
                        @foreach($pendingVerification as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ $product->user->company_name }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td><a class="review-button" href="{{ route('staff.verification-queue.review', $product) }}">Review</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
        </div>

        <div class="card-container">
            <div class="card2">
                <h2 style="font-size: 20px;">Today's Activity</h2>
                <hr>

                @if($todayActivity->isEmpty())
                    <p style="color: #757575; font-size: 17px;">No products updated in the last 24 hours.</p>
                @else
                    <table>
                        <tr>
                            <th>Product Name</th>
                            <th>Distributor Name</th>
                            <th>Status</th>
                            <th>Reviewed</th>
                            <th>Action</th>
                        </tr>
                        @foreach($todayActivity as $product)
                        <tr>
                            <td>{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ $product->status }}</td>
                            <td>{{ $product->updated_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y H:i') }}</td>
                            <td><a class="review-button" href="{{ route('staff.verification-queue.review', $product) }}">View</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
            
            <div class="card2">
                <h2 style="font-size: 20px;">Weekly Performance</h2>
                <hr><br>
                <label for="weekly-progress">Reviews Completed <span style="margin-left: 15rem;">{{ $weeklyUpdatedCount }} / 50</label>
                <progress id="weekly-progress" value="{{ min($weeklyUpdatedCount, 50) }}" max="50">
                    {{ min($weeklyUpdatedCount, 50) }} / 50
                </progress>

                <div class="card-approve">
                    <label for="approved">Approved Products <span style="margin-left: 225px;">{{ $weeklyUpdatedCount }}</label>
                </div>
                <div class="card-reject">
                    <label for="approved">Rejected Products <span style="margin-left: 235px;">{{ $weeklyUpdatedCount }}</label>
                </div>
            </div>
        </div>
    </section>
@endsection