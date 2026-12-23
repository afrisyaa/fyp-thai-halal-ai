@extends('bilingual.layout.layoutStaff')

<title>{{ __('Dashboard') }} - {{ __('Staff') }}</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-family: 'Brush Script MT', cursive;">{{ __('Welcome back, :name!', ['name' => Auth::user()->first_name]) }}</p>
        <br><br>
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Dashboard') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('Human-in-the-loop halal verification system') }}</p>

        <div class="card-container">
            <div class="card">
                <h2>{{ $totalPending }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Pending Reviews') }}</p>
            </div>
            <div class="card">
                <h2>{{ Auth::user()->approved_products }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Approved Products') }}</p>
            </div>
            <div class="card">
                <h2>{{ Auth::user()->rejected_products }}</h2>
                <p style="color: #6B7C76; font-size: 17px;">{{ __('Rejected Products') }}</p>
            </div>
        </div>
        

        <div class="card-container">
            <div class="card2">
                <h2 style="font-size: 20px;">{{ __('Verification Queue') }}</h2>
                <hr>

                @if($pendingVerification->isEmpty())
                    <p style="color: #757575; font-size: 17px;">{{ __('No recent submissions yet.') }}</p>
                @else
                    <table>
                        <tr>
                            <th>{{ __('Product Name') }}</th>
                            <th>{{ __('Distributor Name') }}</th>
                            <th>{{ __('Company Name') }}</th>
                            <th>{{ __('Date Submitted') }}</th>
                            <th>{{ __('Action') }}</th>
                        </tr>
                        @foreach($pendingVerification as $product)
                        <tr>
                            <td class="product-name" data-product="{{ $product->product_id }}">{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ $product->user->company_name }}</td>
                            <td>{{ $product->created_at->format('d/m/Y') }}</td>
                            <td><a class="review-button" href="{{ route('bi.staff.verification-queue.review', $product) }}">{{ __('Review') }}</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
        </div>

        <div class="card-container">
            <div class="card2">
                <h2 style="font-size: 20px;">{{ __('Today\'s Activity') }}</h2>
                <hr>

                @if($todayActivity->isEmpty())
                    <p style="color: #757575; font-size: 17px;">{{ __('No products updated in the last 24 hours.') }}</p>
                @else
                    <table>
                        <tr>
                            <th>{{ __('Product Name') }}</th>
                            <th>{{ __('Distributor Name') }}</th>
                            <th>{{ __('Status') }}</th>
                            <th>{{ __('Reviewed') }}</th>
                            <th>{{ __('Action') }}</th>
                        </tr>
                        @foreach($todayActivity as $product)
                        <tr>
                            <td class="product-name" data-product="{{ $product->product_id }}">{{ $product->product_name }}</td>
                            <td>{{ $product->user->first_name }} {{ $product->user->last_name }}</td>
                            <td>{{ __($product->status) }}</td>
                            <td>{{ $product->updated_at->timezone('Asia/Kuala_Lumpur')->format('d/m/Y H:i') }}</td>
                            <td><a class="review-button" href="{{ route('bi.staff.verification-queue.review', $product) }}">{{ __('View') }}</a></td>
                        </tr>
                        @endforeach
                    </table>
                @endif
            </div>
            
            <div class="card2">
                <h2 style="font-size: 20px;">{{ __('Weekly Performance') }}</h2>
                <hr><br>
                <label for="weekly-progress">{{ __('Reviews Completed') }} <span style="margin-left: 15rem;">{{ $weeklyUpdatedCount }} / 50</label>
                <progress id="weekly-progress" value="{{ min($weeklyUpdatedCount, 50) }}" max="50">
                    {{ min($weeklyUpdatedCount, 50) }} / 50
                </progress>

                <div class="card-approve">
                    <label for="approved">{{ __('Approved Products') }} <span style="margin-left: 225px;">{{ $weeklyUpdatedCount }}</label>
                </div>
                <div class="card-reject">
                    <label for="approved">{{ __('Rejected Products') }} <span style="margin-left: 235px;">{{ $weeklyUpdatedCount }}</label>
                </div>
            </div>
        </div>
    </section>
@endsection
