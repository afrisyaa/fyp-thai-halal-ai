@extends('layout.layoutAdmin')

<title>Edit User</title>

@section('content')
    <section>
        <a href="{{ route('admin.database-user') }}" class="nav-back {{ request()->routeIs('admin.database-user') ? 'active' : '' }}">🡰 Back to User Table</a><br>
        <p style="margin-top: 2%; margin-bottom: 0; font-size: 30px; font-weight: bold;">Edit {{ $user->status }} account</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">Update the information for {{ $user->first_name }} {{ $user->last_name }}</p>

        <div class="card-container">
            <div class="card2">
                @if (session('error'))
                    <p role="alert" style="color: #b42318;">{{ session('error') }}</p>
                @endif
                @if ($errors->any())
                    <div role="alert" style="color: #b42318;">
                        <ul>
                            @foreach ($errors->all() as $error)
                                <li>{{ $error }}</li>
                            @endforeach
                        </ul>
                    </div>
                @endif

                <form method="POST" action="{{ route('admin.database-user.edit.update', $user) }}">
                    @csrf
                    @method('PATCH')

                    <h2>Personal Information</h2>
                    <label for="first_name">First Name</label>
                    <input id="first_name" name="first_name" type="text" value="{{ old('first_name', $user->first_name) }}" maxlength="255" required>

                    <label for="last_name">Last Name</label>
                    <input id="last_name" name="last_name" type="text" value="{{ old('last_name', $user->last_name) }}" maxlength="255" required>

                    <label for="email">Email Address</label>
                    <input id="email" name="email" type="email" value="{{ old('email', $user->email) }}" maxlength="255" required>

                    <label for="phone_number">Phone Number</label>
                    <input id="phone_number" name="phone_number" type="text" value="{{ old('phone_number', $user->phone_number) }}" maxlength="30">

                    <label for="position">Position</label>
                    <input id="position" name="position" type="text" value="{{ old('position', $user->position) }}" maxlength="255">

                    <label for="status">Status</label>
                    <select id="status" name="status" required>
                        <option value="admin" @if(old('status', $user->status) === 'admin') selected @endif>Admin</option>
                        <option value="staff" @if(old('status', $user->status) === 'staff') selected @endif>Staff</option>
                        <option value="distributor" @if(old('status', $user->status) === 'distributor') selected @endif>Distributor</option>
                    </select>
                    <h2>Company Information</h2>
                    <label for="company_name">Company Name</label>
                    <input id="company_name" name="company_name" type="text" value="{{ old('company_name', $user->company_name) }}" maxlength="255">

                    <label for="company_address">Company Address</label>
                    <textarea id="company_address" name="company_address" maxlength="1000" rows="4">{{ old('company_address', $user->company_address) }}</textarea>

                    <label for="business_reg">Business Registration Number</label>
                    <input id="business_reg" name="business_reg" type="text" value="{{ old('business_reg', $user->business_reg) }}" maxlength="100">

                    <h2>Product Review Totals (Staff only)</h2>
                    <label for="approved_products">Approved</label>
                    <input id="approved_products" name="approved_products" type="text" value="{{ old('approved_products', $user->approved_products) }}" maxlength="100">
                    
                    <label for="rejected_products">Rejected</label>
                    <input id="rejected_products" name="rejected_products" type="text" style="margin-bottom: 5%;" value="{{ old('rejected_products', $user->rejected_products) }}" maxlength="100">

                    <button class="profile-save-button" type="submit">Save Changes</button>
                </form>

                <form method="POST" action="{{ route('admin.database-user.edit.delete', $user) }}" onsubmit="return confirm('Delete this staff account?')">
                    @csrf
                    @method('DELETE')
                    <button class="delete-button" type="submit">Delete Account</button>
                </form>
            </div>
        </div>
    </section>
@endsection