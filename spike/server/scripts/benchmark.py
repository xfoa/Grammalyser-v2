import argparse
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
import json
import math
import os
from pathlib import Path
import platform
import random
import resource
import statistics
import subprocess
import sys
import time

from udpipe_spike.analysis import Analyzer
from udpipe_spike.engine import UDPipeEngine


FIXTURES = json.loads((Path(__file__).parents[1] / "fixtures" / "fi.json").read_text())
SHORT = [item["text"] for item in FIXTURES["curated"] + FIXTURES["freeForm"]]
LONG = [
    "Kun olin eilen illalla pitkän ja väsyttävän työpäivän jälkeen matkalla kotiin, päätin mennä ensin kauppaan ostamaan ruokaa, koska jääkaappi oli melkein tyhjä ja lapset tulisivat pian koulusta kotiin.",
    "Opettaja selitti oppilaille, että vaikka suomen kielen sijamuodot voivat aluksi tuntua vaikeilta, niitä voi oppia vähitellen lukemalla paljon erilaisia tekstejä ja kiinnittämällä huomiota sanojen välisiin suhteisiin.",
    "Jos huomenna sää on yhtä hyvä kuin tänään, voisimme pakata eväät reppuun, ottaa pyörät mukaan ja pyöräillä järven rannalle, jossa voisimme levätä, uida ja katsoa lintuja ennen paluuta kaupunkiin.",
    "Moni suomen kielen oppija muistaa hetken, jolloin hän ensimmäistä kertaa ymmärsi kokonaisen keskustelun ilman sanakirjaa, vaikka puhe oli nopeaa ja siinä käytettiin paljon puhekielen ilmauksia.",
    "Kirjastossa työskentelevä ystäväni kertoi, että monet asiakkaat kysyvät häneltä neuvoa hyvän kirjan valitsemiseen, mutta vastaus riippuu aina siitä, pitääkö lukija enemmän jännityksestä, historiasta vai nykyajasta.",
    "Vaikka junamatka Helsingistä Ouluun kestää useita tunteja, matkustajilla on aikaa lukea, työskennellä tai vain katsoa maisemia, jotka muuttuvat matkan aikana etelän pelloista pohjoisen metsiksi.",
    "En tiennyt mitä sanoa, kun hän kysyi minulta, miksi en ollut vastannut hänen viesteihinsä, joten pyysin anteeksi ja selitin, että puhelimeni akku oli loppunut eikä minulla ollut laturia mukana.",
    "Uuden asunnon valitseminen ei ole helppoa, sillä täytyy ottaa huomioon hinta, sijainti, kulkuyhteydet, naapurusto ja palvelut, eivätkä kaikki perheen jäsenet välttämättä pidä samoja asioita tärkeinä.",
    "Kesäisin kaupungin puistot täyttyvät ihmisistä, jotka tapaavat ystäviään, pelaavat pelejä, järjestävät piknikkejä tai nauttivat auringosta, mutta talvella samat paikat ovat usein hiljaisia ja lumisia.",
    "Tutkimuksessa verrattiin eri kielten oppimistapoja ja havaittiin, että säännöllinen harjoittelu, selkeä palaute ja aito kommunikointi auttavat oppilaita enemmän kuin pelkkien sääntöjen ulkoa opettelu.",
    "Kun bussi ei tullut ajoissa ja alkoi sataa, kaikki pysäkillä odottaneet ihmiset siirtyivät katoksen alle, jossa he alkoivat puhua säästä, myöhästyvistä junista ja kaupungin liikenneongelmista.",
    "Haluaisin oppia puhumaan suomea sujuvammin, mutta minulla on usein liian vähän aikaa harjoitella, koska työ, opiskelu ja perheen arki vievät suurimman osan päivästä ja illalla olen jo väsynyt.",
    "Jokaisella sanalla voi olla useita merkityksiä, ja lauseen yhteys ratkaisee usein sen, mitä kirjoittaja on tarkoittanut, minkä vuoksi automaattisen analyysin tuloksia täytyy aina arvioida varoen.",
    "Päätimme peruuttaa retken, koska sääennuste lupasi ukkosta ja kovaa tuulta, emmekä halunneet ottaa riskiä, vaikka olimme jo ostaneet liput ja suunnitelleet reitin huolellisesti useita viikkoja.",
    "Vanhan talon remontti osoittautui odotettua kalliimmaksi, kun työntekijät löysivät vaurioituneita rakenteita seinien sisältä, joten omistajien täytyi muuttaa suunnitelmia ja hakea lisää rahoitusta pankista.",
    "Hän sanoi tulevansa tapaamiseen, mutta ei kertonut tarkkaa aikaa, joten emme tienneet, pitäisikö meidän odottaa häntä aulassa vai aloittaa kokous ilman häntä ja kertoa myöhemmin päätöksistä.",
    "Vaikka teknologia kehittyy nopeasti, hyvän opetuksen perusta pysyy samana: opettajan täytyy ymmärtää oppilaan tarpeita, selittää vaikeat asiat selkeästi ja antaa mahdollisuus kysyä ja kokeilla.",
    "Matkalla pohjoiseen näimme monia pieniä kyliä, joissa oli vain muutama talo, kauppa ja koulu, mutta asukkaat kertoivat pitävänsä rauhasta, luonnon läheisyydestä ja vahvasta yhteisöstä.",
    "Kun luet vierasta kieltä, sinun ei tarvitse ymmärtää jokaista sanaa, vaan voit usein päätellä tekstin pääasian yhteyden avulla ja palata myöhemmin niihin kohtiin, jotka ovat sinulle tärkeitä.",
    "Olisimme voineet valita halvemman hotellin kauempana keskustasta, mutta päätimme maksaa hieman enemmän, jotta pääsisimme kävelemään nähtävyyksille emmekä tarvitsisi autoa tai julkista liikennettä joka päivä."
]


def summary(values):
    ordered = sorted(values)
    return {
        "count": len(values),
        "p50Ms": round(ordered[math.ceil(0.50 * len(ordered)) - 1], 3),
        "p95Ms": round(ordered[math.ceil(0.95 * len(ordered)) - 1], 3),
        "p99Ms": round(ordered[math.ceil(0.99 * len(ordered)) - 1], 3),
        "minMs": round(ordered[0], 3),
        "maxMs": round(ordered[-1], 3),
        "meanMs": round(statistics.fmean(ordered), 3),
    }


def rss_kib(pid):
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except FileNotFoundError:
        return None
    return None


def make_cases(repetitions, length, seed):
    source = SHORT if length == "mixed-short" else LONG
    randomizer = random.Random(seed)
    return [randomizer.choice(source) for _ in range(repetitions)]


def in_process(model, repetitions, seed, length):
    start = time.perf_counter_ns()
    analyzer = Analyzer(UDPipeEngine(model))
    cold = (time.perf_counter_ns() - start) / 1_000_000
    cases = make_cases(repetitions, length, seed)
    for text in cases[:min(20, repetitions)]:
        analyzer.analyze("fi", "en", text)
    latencies = []
    for text in cases:
        start = time.perf_counter_ns()
        analyzer.analyze("fi", "en", text)
        latencies.append((time.perf_counter_ns() - start) / 1_000_000)
    return {"mode": "in-process", "length": length, "coldModelLoadMs": round(cold, 3), "warm": summary(latencies), "maxRssKiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def request(port, text, timeout):
    connection = HTTPConnection("127.0.0.1", port, timeout=timeout)
    body = json.dumps({"sourceLanguage": "fi", "targetLanguage": "en", "text": text})
    started = time.perf_counter_ns()
    try:
        connection.request("POST", "/v1/analyze", body, {"Content-Type": "application/json"})
        response = connection.getresponse()
        response.read()
        return (time.perf_counter_ns() - started) / 1_000_000, response.status
    except OSError:
        return (time.perf_counter_ns() - started) / 1_000_000, 0
    finally:
        connection.close()


def http(model, repetitions, seed, port, python, concurrency, length, timeout):
    environment = dict(os.environ)
    environment["UDPIPE_MODEL_PATH"] = model
    environment["PYTHONPATH"] = str(Path(__file__).parents[1])
    started = time.perf_counter_ns()
    process = subprocess.Popen([python, "-m", "udpipe_spike.server", "--port", str(port)], env=environment, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        while True:
            if process.poll() is not None:
                raise RuntimeError("benchmark-server-exited")
            try:
                connection.request("GET", "/health")
                response = connection.getresponse()
                response.read()
                if response.status == 200:
                    break
            except OSError:
                connection.close()
                connection = HTTPConnection("127.0.0.1", port, timeout=10)
                time.sleep(0.005)
        cold = (time.perf_counter_ns() - started) / 1_000_000
        cases = make_cases(repetitions, length, seed)
        for text in cases[:min(20, repetitions)]:
            status = request(port, text, timeout)[1]
            if status != 200:
                raise RuntimeError("warm-up-request-failed")
        rss_samples = [rss_kib(process.pid)]
        stop = False
        def sample_memory():
            while not stop:
                value = rss_kib(process.pid)
                if value is not None:
                    rss_samples.append(value)
                time.sleep(0.01)
        from threading import Thread
        sampler = Thread(target=sample_memory, daemon=True)
        sampler.start()
        started = time.perf_counter_ns()
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            observations = list(executor.map(lambda text: request(port, text, timeout), cases))
        elapsed = (time.perf_counter_ns() - started) / 1_000_000_000
        stop = True
        sampler.join(timeout=1)
        rss_samples.append(rss_kib(process.pid))
        latencies = [item[0] for item in observations]
        statuses = {}
        for _, status in observations:
            statuses[str(status)] = statuses.get(str(status), 0) + 1
        return {"mode": "loopback-http", "length": length, "concurrency": concurrency, "coldUntilHealthMs": round(cold, 3), "warm": summary(latencies), "successfulWarm": summary([latency for latency, status in observations if status == 200]) if any(status == 200 for _, status in observations) else None, "throughputRequestsPerSecond": round(repetitions / elapsed, 3), "elapsedSeconds": round(elapsed, 3), "statusCounts": statuses, "serverMaxRssKiB": max(value for value in rss_samples if value is not None), "requestBytes": {"min": min(len(text.encode()) for text in cases), "max": max(len(text.encode()) for text in cases), "mean": round(statistics.fmean(len(text.encode()) for text in cases), 2)}, "warmupRequests": min(20, repetitions), "seed": seed, "requestTimeoutSeconds": timeout}
    finally:
        connection.close()
        process.terminate()
        process.wait(timeout=5)
        process.stdout.close()
        process.stderr.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--mode", choices=["in-process", "http"], required=True)
    parser.add_argument("--repetitions", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261227)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--concurrency", type=int, default=1)
    parser.add_argument("--length", choices=["mixed-short", "long"], default="mixed-short")
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument("--output")
    arguments = parser.parse_args()
    if arguments.repetitions < 1 or arguments.concurrency < 1:
        raise SystemExit("repetitions and concurrency must be positive")
    if arguments.mode == "in-process":
        result = in_process(arguments.model, arguments.repetitions, arguments.seed, arguments.length)
    else:
        result = http(arguments.model, arguments.repetitions, arguments.seed, arguments.port, arguments.python, arguments.concurrency, arguments.length, arguments.timeout)
    result["environment"] = {"python": platform.python_version(), "platform": platform.platform(), "processor": platform.processor(), "logicalCpus": os.cpu_count()}
    result["model"] = Path(arguments.model).name
    result["repetitions"] = arguments.repetitions
    result["percentileMethod"] = "nearest-rank"
    serialized = json.dumps(result, indent=2) + "\n"
    if arguments.output:
        Path(arguments.output).write_text(serialized, encoding="utf-8")
    print(serialized, end="")


if __name__ == "__main__":
    main()
