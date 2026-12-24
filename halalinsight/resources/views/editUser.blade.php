@extends('layout.layoutAdmin')

@section('title', 'Edit User')
@section('subtitle', 'Update the information for '.$user->first_name.' '.$user->last_name)
@section('back')
    <a class="back" href="{{ route('admin.database-user') }}"><x-bi.icon name="back" />Back to Users</a>
@endsection

@section('content')
    <div class="form-width stack">
        <form class="stack" id="edit-form" method="POST" action="{{ route('admin.database-user.edit.update', $user) }}">
            @csrf
            @method('PATCH')
            <section class="card">
                <div class="card-head">
                    <h2>Personal Information</h2>
                    <span class="badge grey">{{ $user->status === 'staff' ? 'Halal officer' : 'Distributor' }}</span>
                </div>
                <div class="card-body grid2">
                    <div class="field">
                        <label for="first_name">First Name</label>
                        <input class="input" id="first_name" name="first_name" type="text" value="{{ old('first_name', $user->first_name) }}" maxlength="255" required>
                    </div>
                    <div class="field">
                        <label for="last_name">Last Name</label>
                        <input class="input" id="last_name" name="last_name" type="text" value="{{ old('last_name', $user->last_name) }}" maxlength="255" required>
                    </div>
                    <div class="field">
                        <label for="email">Email Address</label>
                        <input class="input" id="email" name="email" type="email" value="{{ old('email', $user->email) }}" maxlength="255" required>
                    </div>
                    <div class="field">
                        <label for="phone_number">Phone Number</label>
                        <input class="input" id="phone_number" name="phone_number" type="text" value="{{ old('phone_number', $user->phone_number) }}" maxlength="30">
                    </div>
                    <div class="field">
                        <label for="position">Position</label>
                        <input class="input" id="position" name="position" type="text" value="{{ old('position', $user->position) }}" maxlength="255">
                    </div>
                </div>
            </section>

            <section class="card">
                <div class="card-head"><h2>Company Information</h2></div>
                <div class="card-body">
                    <div class="field">
                        <label for="company_name">Company Name</label>
                        <input class="input" id="company_name" name="company_name" type="text" value="{{ old('company_name', $user->company_name) }}" maxlength="255">
                    </div>
                    <div class="field">
                        <label for="company_address">Company Address</label>
                        <textarea class="input" id="company_address" name="company_address" maxlength="1000" rows="3">{{ old('company_address', $user->company_address) }}</textarea>
                    </div>
                    <div class="field">
                        <label for="business_reg">Business Registration Number</label>
                        <input class="input" id="business_reg" name="business_reg" type="text" value="{{ old('business_reg', $user->business_reg) }}" maxlength="100">
                    </div>
                </div>
            </section>
        </form>

        @if ($user->status === 'staff')
            <section class="card">
                <div class="card-head"><h2>Product Reviews</h2></div>
                <div class="row"><span>Approved: {{ $user->approved_products }}</span><span>Rejected: {{ $user->rejected_products }}</span></div>
            </section>
        @endif

        <div class="actions" style="justify-content: space-between;">
            <form method="POST" action="{{ route('admin.database-user.edit.delete', $user) }}" onsubmit="return confirm('Delete this account?')">
                @csrf
                @method('DELETE')
                <button class="button red" type="submit"><x-bi.icon name="x" />Delete Account</button>
            </form>
            <button class="button" type="submit" form="edit-form"><x-bi.icon name="ok" />Save Changes</button>
        </div>
    </div>
@endsection
