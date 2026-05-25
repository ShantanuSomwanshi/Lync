function authGuard() {
  if (!localStorage.getItem('lync_auth_state')) {
    window.location.href = 'auth.html';
  }
}

function renderDock(activePage) {
  const pages = [
    { name: 'feed',    label: 'Feed',    href: 'feed.html' },
    { name: 'post',    label: 'Post',    href: 'post.html' },
    { name: 'profile', label: 'Profile', href: 'profile.html' },
    { name: 'my-apps', label: 'My Apps', href: 'my-applications.html' },
    { name: 'teams',   label: 'Teams',   href: 'teams.html' },
  ];

  const links = pages.map(p => {
    const cls = p.name === activePage ? 'active' : '';
    return `<a href="${p.href}" class="${cls}">${p.label}</a>`;
  }).join('');

  const logout = `<a href="#" onclick="
    localStorage.removeItem('lync_auth_state');
    localStorage.removeItem('lync_user');
    window.location.href='auth.html';
    return false;
  " style="color:#F87171;">Logout</a>`;

  const dock = document.getElementById('dock');
  if (dock) dock.innerHTML = links + logout;
}
