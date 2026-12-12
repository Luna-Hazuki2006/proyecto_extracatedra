const inputL = document.getElementById("distancia_torres")
const inputH = document.getElementById("altura_torres")
const inputX0 = document.getElementById("punto_x")
const inputTirantes = document.getElementById("num_tirantes")

function sincronizarEtiquetas() {
    const L = parseFloat(inputL.value)
    const mitad = L / 2
    inputX0.min = -mitad
    inputX0.max = mitad
    if (parseFloat(inputX0.value) > mitad) inputX0.value = mitad
    if (parseFloat(inputX0.value) < -mitad) inputX0.value = -mitad

    document.getElementById("lbl-L").textContent = `${L} m`
    document.getElementById("lbl-H").textContent = `${inputH.value} m`
    document.getElementById("lbl-x0").textContent = `${inputX0.value} m`
    document.getElementById("lbl-tirantes").textContent = inputTirantes.value
}

async function actualizarSimulacion() {
    sincronizarEtiquetas()

    const payload = {
        distancia_torres: parseFloat(inputL.value),
        altura_torres: parseFloat(inputH.value),
        punto_x: parseFloat(inputX0.value),
        num_tirantes: parseInt(inputTirantes.value)
    }

    const respuesta = await fetch("/api/simular", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    })

    const data = await respuesta.json()

    document.getElementById("grafico-puente").src = data.imagen
    document.getElementById("res-p").textContent = `${data.valor_p} m`
    document.getElementById("res-y0").textContent = `${data.y0} m`
    document.getElementById("res-long").textContent = `${data.longitud_derecha} m / ${data.longitud_total} m`
}

const inputs = [inputL, inputH, inputX0, inputTirantes].filter(Boolean);

inputs.forEach(el => {
    el.addEventListener("input", sincronizarEtiquetas);
    el.addEventListener("change", actualizarSimulacion);
});

document.getElementById("simular").addEventListener("click", actualizarSimulacion)