import math


def order_priority(order):
    return (
        order.get("due", 999),
        not order.get("rush", False),
        -order.get("penalty_per_day", 0),
        order.get("id", ""),
    )


def build_production_plan(briefing, master):
    day = briefing["day"]

    orders = sorted(
        briefing["orders"],
        key=order_priority
    )

    stock = dict(briefing["stock"])
    station_status = briefing["station_status"]
    last_product = dict(briefing["last_product_on_station"])

    station_used = {s: 0.0 for s in master["stations"]}
    predicted_done = {
        order["id"]: dict(order.get("wip", {}))
        for order in orders
    }

    runs = []

    for station, station_info in master["stations"].items():

        status = station_status.get(station, "UP")

        if status == "DOWN":
            continue

        capacity = station_info["capacity_min_per_day"]

        # Conservative estimate when a station is degraded.
        if status == "DEGRADED":
            capacity *= 0.5

        for order in orders:
            product_code = order["product"]
            product = master["products"].get(product_code)

            if product is None:
                continue

            route = product["routing_min_per_unit"]
            route_stations = list(route)

            if station not in route_stations:
                continue

            station_index = route_stations.index(station)
            done = predicted_done[order["id"]]

            if station_index == 0:
                target = math.ceil(order["qty"] * 1.15)
                available_wip = max(
                    0,
                    target - done.get(station, 0)
                )
            else:
                previous_station = route_stations[station_index - 1]

                available_wip = max(
                    0,
                    done.get(previous_station, 0)
                    - done.get(station, 0)
                )

            if available_wip <= 0:
                continue

            processing_time = route[station]

            previous_product = last_product.get(station)
            setup_time = (
                0
                if previous_product == product_code
                else station_info["setup_min"]
            )

            remaining_capacity = (
                capacity - station_used[station]
            )

            if remaining_capacity <= setup_time:
                continue

            capacity_qty = int(
                (remaining_capacity - setup_time)
                // processing_time
            )

            # Calculate available material for this station.
            station_bom = [
                item
                for item in product["bom"]
                if item["station"] == station
            ]

            material_qty = min(
                [
                    int(
                        stock.get(item["material"], 0)
                        // item["qty"]
                    )
                    for item in station_bom
                ] or [10**9]
            )

            quantity = min(
                available_wip,
                capacity_qty,
                material_qty
            )

            if quantity <= 0:
                continue

            runs.append({
                "order": order["id"],
                "station": station,
                "qty": quantity,
            })

            station_used[station] += (
                setup_time + quantity * processing_time
            )

            # Reserve materials for this proposed production run.
            for item in station_bom:
                material = item["material"]
                stock[material] = (
                    stock.get(material, 0)
                    - item["qty"] * quantity
                )

            # Estimate good output after normal scrap.
            scrap_rate = 0.01 if station == "S5" else 0.005

            good_output = int(
                round(quantity * (1 - scrap_rate))
            )

            done[station] = (
                done.get(station, 0) + good_output
            )

            last_product[station] = product_code

    return {
        "day": day,
        "runs": runs,
        "purchases": [],
        "overtime": {},
    }
