{{-- Profile page content for both roles ($role = distributor or staff) --}}
@php
    $user = auth()->user();
    $sections = [
        'personal' => ['Personal Information', [
            'Full Name' => trim($user->first_name.' '.$user->last_name), 'Email Address' => $user->email,
            'Phone Number' => $user->phone_number, 'Position' => $user->position,
        ], [ // name, label, max length, required
            ['first_name', 'First Name', 255, true], ['last_name', 'Last Name', 255, true], ['phone_number', 'Phone Number', 30, false],
            ['email', 'Email Address', 255, true], ['position', 'Position', 255, false],
        ]],
        'company' => ['Company Information', [
            'Company Name' => $user->company_name, 'Address' => $user->company_address, 'Registration Number' => $user->business_reg,
        ], [
            ['company_name', 'Company Name', 255, true], ['company_address', 'Address', 255, true], ['business_reg', 'Registration Number', 255, true],
        ]],
    ];
@endphp

@include('bilingual.partials.messages')

<div class="profile">
    <section class="card card-body">
        <div class="who">
            <span class="avatar"><x-bi.icon name="user" /></span>
            <h2>{{ $user->first_name }} {{ $user->last_name }}</h2>
            <p class="muted">{{ __(ucfirst($role)) }}</p>
        </div>
        <dl class="pairs">
            <div><dt>{{ __('ID Number:') }}</dt><dd>{{ $user->id }}</dd></div>
            <div><dt>{{ __('Member Since:') }}</dt><dd>{{ $user->created_at->format('d/m/Y') }}</dd></div>
            <div><dt>{{ __('Account Status:') }}</dt><dd><x-bi.badge status="Active" /></dd></div>
        </dl>
        <p class="small" style="margin-top: 16px">{{ __('Last updated on :date', ['date' => $user->updated_at->format('d/m/Y')]) }}</p>
    </section>

    <div class="stack">
        @foreach ($sections as $section => [$heading, $values, $fields])
            <section class="card">
                <div class="card-head" style="min-height: 65px"><h2>{{ __($heading) }}</h2></div>
                <div class="card-body">
                    <div class="saved {{ $section === 'personal' ? 'grid2' : '' }}">
                        @foreach ($values as $label => $value)
                            <div class="field"><span class="label">{{ __($label) }}</span><div class="value">{{ $value ?: '-' }}</div></div>
                        @endforeach
                    </div>

                    <details class="edit" @if ($errors->any() && old('section') === $section) open @endif>
                        <summary class="button line table">{{ __('Edit') }}</summary>
                        <form method="POST" action="{{ route("$role.profile.update") }}">
                            @csrf
                            @method('PATCH')
                            <input type="hidden" name="section" value="{{ $section }}">
                            <div class="{{ $section === 'personal' ? 'grid2' : '' }}">
                                @foreach ($fields as [$name, $label, $max, $required])
                                    <div class="field">
                                        <label for="{{ $name }}">{{ __($label) }}</label>
                                        <input class="input" id="{{ $name }}" name="{{ $name }}" type="{{ $name === 'email' ? 'email' : 'text' }}" value="{{ old($name, $user->$name) }}" maxlength="{{ $max }}" @required($required)>
                                    </div>
                                @endforeach
                            </div>
                            <div class="actions"><button class="button" type="submit">{{ __('Save Changes') }}</button></div>
                        </form>
                    </details>
                </div>
            </section>
        @endforeach
    </div>
</div>
