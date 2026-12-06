import argparse
import csv
import hashlib
import importlib.metadata
import json
import os
import platform
from pathlib import Path
from .data import dump, parse, read
from .generate import suite
from .heuristic import ffd
from .exact import solve
from .validation import validate


def run(instance, method, args, log=None):
    if method == 'ffd':
        return ffd(instance)
    return solve(instance, method, args.time_limit, not args.no_reduction, log)


def metadata(args):
    versions = {}
    for name in ['gurobipy','pyscipopt','numpy']:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    cpu = platform.processor()
    if Path('/proc/cpuinfo').exists():
        cpu = next((s.split(':',1)[1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines() if s.startswith('model name')), cpu)
    return dict(python=platform.python_version(),platform=platform.platform(),cpu=cpu,
                logical_cpus=os.cpu_count(), packages=versions, arguments=vars(args),
                base_commit='a2943f1ea499052a24b09e428c8ccc51956a7124')


def main():
    parser = argparse.ArgumentParser(description='Bin packing com capacidades heterogêneas e conflitos')
    commands = parser.add_subparsers(dest='command', required=True)
    methods = ['ffd', 'scip', 'gurobi']

    generator = commands.add_parser('generate')
    generator.add_argument('--out', default='instances')
    for name in ('solve', 'benchmark'):
        command = commands.add_parser(name)
        command.add_argument('--time-limit', type=float, default=10)
        command.add_argument('--no-reduction', action='store_true')
        command.add_argument('--out', required=True)
        if name == 'solve':
            command.add_argument('instance')
            command.add_argument('--method', choices=methods, required=True)
        else:
            command.add_argument('--instances', default='instances')
            command.add_argument('--methods', nargs='+', choices=methods, default=methods)

    validator = commands.add_parser('validate')
    validator.add_argument('instance')
    validator.add_argument('result')
    args = parser.parse_args()

    if args.command == 'generate':
        suite(args.out)
    elif args.command == 'validate':
        result = json.loads(Path(args.result).read_text(encoding='utf-8'))
        validate(read(args.instance), result)
        print('Solução válida')
    elif args.command == 'solve':
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        result = run(read(args.instance), args.method, args, str(output.with_suffix('.log')))
        dump(result, output)
        print(result['status'], result['objective'])
        if result['status'] in ('error', 'unavailable'):
            raise SystemExit(2)
    else:
        out = Path(args.out)
        if out.exists() and any(out.iterdir()):
            parser.error('Use diretório de saída vazio para preservar resultados anteriores')
        paths = sorted(Path(args.instances).glob('*.json'))
        if not paths:
            parser.error('Nenhuma instância encontrada')
        out.mkdir(parents=True, exist_ok=True)
        dump(metadata(args), out / 'environment.json')
        fields = [
            'instance_id', 'n', 'method', 'status', 'raw_status', 'objective',
            'lower_bound', 'gap_percent', 'native_gap', 'build_seconds',
            'optimization_seconds', 'total_seconds', 'validated', 'input_sha256', 'error',
        ]
        has_errors = False
        with (out / 'summary.csv').open('w', newline='', encoding='utf-8') as summary:
            writer = csv.DictWriter(summary, fieldnames=fields, extrasaction='ignore')
            writer.writeheader()
            for path in paths:
                source = path.read_bytes()
                instance = parse(json.loads(source.decode('utf-8')))
                digest = hashlib.sha256(source).hexdigest()
                for method in args.methods:
                    name = f'{path.stem}_{method}'
                    result = run(instance, method, args, str(out / f'{name}.log'))
                    result.update(n=len(instance.items), input_sha256=digest)
                    dump(result, out / f'{name}.json')
                    writer.writerow(result)
                    summary.flush()
                    print(name, result['status'], result['objective'], flush=True)
                    has_errors |= result['status'] == 'error'
        if has_errors:
            raise SystemExit(2)


if __name__ == '__main__':
    main()
