// The socket state is authoritative; never present its last snapshot as live after a disconnect.
export function pulseStatus(state:any, online:boolean):string {
 if(!online)return 'Server getrennt · Status unbekannt';
 if(state.hr_connected)return state.hr_fresh?'Verbunden · frisches Signal':'Verbunden · kein frisches Signal';
 if(state.hr_reconnecting)return 'Verbindung wird wiederhergestellt';
 if(state.connections?.hr?.status==='connecting')return 'Suche / Verbindung läuft';
 return 'Nicht verbunden';
}
