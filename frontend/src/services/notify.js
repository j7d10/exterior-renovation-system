export const notify=text=>window.dispatchEvent(new CustomEvent('app-error',{detail:text}))
