<!DOCTYPE html>
<html>
<head>
	<meta charset="UTF-8" />
	<meta name="viewport" content="width=device-width, initial-scale=1.0" />
	<title>Logout</title>
	<link rel="stylesheet" href="${url.resourcesPath}/app/assets/logout-dist/assets/index-Ceqz1022.css">
</head>

<body>
	<div class="mx-auto flex min-h-[80vh] w-full max-w-md flex-col justify-center p-4 sm:p-6">
		<div class="mx-auto w-full max-w-72.5 rounded-2xl border border-blue-300 bg-white/80 p-6 shadow-2xl backdrop-blur-lg sm:max-w-md sm:p-8">
			<h2 class="text-center text-2xl font-bold text-slate-800 sm:text-3xl">Wylogowanie</h2>
			<p class="mt-2 text-center text-sm text-slate-600">Czy na pewno chcesz zakończyć bieżącą sesję?</p>
			<form action="${(url.logoutConfirmAction!'')}" method="post" class="mt-6">
				<#if logoutConfirm?? && logoutConfirm.code??>
					<input type="hidden" name="session_code" value="${logoutConfirm.code}" />
				</#if>
				<#if client?? && client.clientId??>
					<input type="hidden" name="client_id" value="${client.clientId}" />
				</#if>
				<#if tabId??>
					<input type="hidden" name="tab_id" value="${tabId}" />
				</#if>
				<button type="submit" name="confirmLogout" value="true" class="flex w-full items-center justify-center rounded-xl bg-blue-600 py-3.5 text-sm font-bold text-white shadow-lg shadow-blue-200 transition hover:bg-blue-700 active:scale-[0.98]">Potwierdź wylogowanie</button>
			</form>
			<a class="mt-3 flex w-full items-center justify-center rounded-xl border border-slate-300 bg-white py-3.5 text-sm font-semibold text-slate-700 transition hover:border-blue-300 hover:text-blue-700" href="${(client.baseUrl!'http://localhost:5173/')}">Wróć do aplikacji</a>
		</div>
	</div>
</body>
</html>
