@extends('layout.layoutDistributor')

<title>Upload Product</title>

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
        <p style="margin-top: 0; margin-bottom: 0; font-size: 30px; font-weight: bold;">Upload Product</p>

        @if (isset($aiFailures) && $aiFailures->isNotEmpty())
            <div role="alert" style="margin-top: 1rem; padding: 1rem; color: #842029; background: #f8d7da; border: 1px solid #f5c2c7; border-radius: 6px;">
                @foreach ($aiFailures as $failure)
                    <p style="margin: 0 0 0.5rem;">
                        AI analysis failed for {{ $failure->product_name }}. Please upload the product again.
                    </p>
                @endforeach
            </div>
        @endif

        <div class="card-container">
            <div class="card2">
                <form method="POST" action="{{ route('distributor.products.store') }}" enctype="multipart/form-data">
                    @csrf
                    <div class="form-group">
                        <h2 style="font-size: 20px;"><label for="product_name">Product Name</label></h2>
                        <input type="text" id="product_name" name="product_name" value="{{ old('product_name') }}" placeholder="e.g. Rice Cracker" required>
                    </div>

                    <br>
                    <h2 style="font-size: 20px;">Upload Product Ingredient Image</h2>
                    <label style="font-size: 15px;" for="ingredient_image">Select an image:</label>
                    <input style="font-size: 13px;" type="file" id="ingredient_image" name="ingredient_image" accept="image/*" required><br><br>
                    <input style="font-size: 13px;" type="reset" value="Reset">
                    <br>
                    <div style="display: flex; justify-content: center;">
                        <input type="submit" value="Upload Product">
                    </div>
                </form>
            </div>
        </div>
    </section>

    @if (session('status'))
        <script>
            window.alert(@json(session('status')));
        </script>
    @endif
@endsection