@extends('bilingual.layout.layoutApp')

@section('title', __('Upload Product'))
@section('subtitle', __('Extract ingredients from Thai product labels instantly'))

@section('content')
    <form id="upload-form" class="stack form-width" method="POST" action="{{ route('bi.distributor.products.store') }}" enctype="multipart/form-data">
        @csrf
        @if ((isset($aiFailures) && $aiFailures->isNotEmpty()) || session('status') || $errors->any())
            <div>
                @foreach ($aiFailures ?? [] as $failure)
                    <p class="alert" role="alert">{{ __('AI analysis failed for :name. Please upload the product again.', ['name' => $failure->product_name]) }}</p>
                @endforeach
                @include('bilingual.partials.messages')
            </div>
        @endif

        <section class="card card-body">
            <div class="field" style="margin: 0">
                <label for="product_name">{{ __('Product Name') }}</label>
                <input class="input" type="text" id="product_name" name="product_name" value="{{ old('product_name') }}" placeholder="{{ __('e.g. Rice Cracker') }}" maxlength="255" required>
            </div>
        </section>

        <section class="card">
            <div class="card-head"><h2>{{ __('Upload Product Ingredient Image') }}</h2></div>
            <div class="card-body">
                {{-- the file input covers the whole box, so clicking and dropping both work --}}
                <div class="drop" id="drop">
                    <span class="tile" id="drop-icon"><x-bi.icon name="up" /></span>
                    <img id="preview" alt="" hidden>
                    <h3 id="drop-text">{{ __('Drop image here') }}</h3>
                    <p class="muted">{{ __('or click to browse') }}</p>
                    <span class="button line"><x-bi.icon name="img" />{{ __('Select Image') }}</span>
                    <input type="file" id="ingredient_image" name="ingredient_image" accept="image/*" aria-label="{{ __('Upload Product Ingredient Image') }}" required>
                </div>
            </div>
        </section>

        <div class="actions">
            <button type="reset" class="button line">{{ __('Reset') }}</button>
            <button type="submit" class="button" id="submit">{{ __('Analyze Product') }}</button>
        </div>
    </form>
@endsection

@section('script')
    <script>
        const form = document.getElementById('upload-form');
        const input = document.getElementById('ingredient_image');
        const drop = document.getElementById('drop');
        const preview = document.getElementById('preview');
        const text = document.getElementById('drop-text');
        const emptyText = text.textContent;

        const showFile = () => {
            const file = input.files[0];
            URL.revokeObjectURL(preview.src);
            preview.hidden = !file;
            document.getElementById('drop-icon').hidden = !!file;
            text.textContent = file ? file.name : emptyText;
            if (file) preview.src = URL.createObjectURL(file);
        };

        input.addEventListener('change', showFile);
        form.addEventListener('reset', () => setTimeout(showFile));
        ['dragenter', 'dragover'].forEach((name) => drop.addEventListener(name, () => drop.classList.add('over')));
        ['dragleave', 'drop'].forEach((name) => drop.addEventListener(name, () => drop.classList.remove('over')));
        // one click only, so the product is not sent twice
        form.addEventListener('submit', () => { document.getElementById('submit').disabled = true; });
        window.addEventListener('pageshow', () => { document.getElementById('submit').disabled = false; });
    </script>
@endsection
