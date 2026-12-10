const base=import.meta.env?.VITE_API_BASE_URL||''
const unavailable=status=>`AI service is temporarily unavailable${status?` (HTTP ${status})`:''}. Check the backend connection and try again.`

export async function readAiResponse(response) {
 let raw
 try{raw=await response.text()}catch{throw new Error('The AI response was interrupted. Please try again.')}
 if(!raw.trim())throw new Error(unavailable(response.status))
 let value
 try{value=JSON.parse(raw)}catch{throw new Error(unavailable(response.status))}
 if(!response.ok)throw new Error(typeof value?.detail==='string'?value.detail:`AI request failed (HTTP ${response.status}). Please try again.`)
 if(!value||typeof value!=='object'||Array.isArray(value))throw new Error(unavailable(response.status))
 return value
}

export async function requestAI(path,body) {
 let response
 try{response=await fetch(base+'/api/ai'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})}
 catch{throw new Error('Cannot reach the AI backend. Check that the app is running and try again.')}
 return readAiResponse(response)
}
